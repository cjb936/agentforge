"""
Webhook endpoints for receiving external webhooks
"""

from fastapi import APIRouter, Request, HTTPException, status, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import hmac
import structlog

from core.database import get_db
from models.agent import Agent
from agent_engine.executor import AgentExecutor
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()
logger = structlog.get_logger()


class WebhookPayload(BaseModel):
    data: dict
    event_type: Optional[str] = None


@router.post("/receive/{agent_id}")
async def receive_webhook(
    agent_id: int,
    request: Request,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    x_webhook_secret: Optional[str] = Header(None, alias="X-Webhook-Secret")
):
    """
    Receive a webhook and trigger agent execution
    
    The webhook can optionally include a secret for authentication
    """
    try:
        # Verify agent exists and is active
        result = await db.execute(
            select(Agent).where(
                Agent.id == agent_id,
                Agent.is_active == True
            )
        )
        agent = result.scalar_one_or_none()
        
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found or inactive"
            )
        
        # Verify webhook secret if configured
        webhook_secret = agent.config.get("webhook_secret")
        if webhook_secret and x_webhook_secret:
            if not hmac.compare_digest(webhook_secret, x_webhook_secret):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid webhook secret"
                )
        
        # Get raw body for signature verification (if needed)
        body = await request.body()
        
        # Execute agent with webhook payload
        executor = AgentExecutor()
        execution_result = await executor.execute(
            agent,
            input_data={
                "webhook_payload": payload,
                "headers": dict(request.headers),
                "query_params": dict(request.query_params),
                "event_type": payload.get("event_type")
            }
        )
        
        logger.info(
            "webhook_received",
            agent_id=agent_id,
            success=execution_result.get("success", False)
        )
        
        return {
            "success": True,
            "message": "Webhook processed",
            "execution_result": execution_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("webhook_processing_failed", agent_id=agent_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process webhook"
        )


@router.get("/agents/{agent_id}/webhook-url")
async def get_webhook_url(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get the webhook URL for an agent"""
    result = await db.execute(
        select(Agent).where(
            Agent.id == agent_id,
            Agent.user_id == current_user["user_id"]
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Generate webhook URL (in production, use actual domain)
    webhook_url = f"/api/v1/webhooks/receive/{agent_id}"
    webhook_secret = agent.config.get("webhook_secret")
    
    return {
        "webhook_url": webhook_url,
        "has_secret": bool(webhook_secret),
        "instructions": "Send POST requests to this URL with your payload. Include X-Webhook-Secret header if secret is configured."
    }

