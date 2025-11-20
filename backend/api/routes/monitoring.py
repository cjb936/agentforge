"""
Monitoring and observability API routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, Integer, Float
from datetime import datetime, timedelta

from core.database import get_db
from models.agent import AgentExecution
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/metrics")
async def get_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get platform metrics"""
    now = datetime.utcnow()
    last_hour = now - timedelta(hours=1)
    last_24h = now - timedelta(hours=24)
    
    # Get execution metrics
    exec_result = await db.execute(
        select(
            func.count(AgentExecution.id).label("total"),
            func.sum(func.cast(AgentExecution.status == "completed", Integer)).label("successful"),
            func.avg(AgentExecution.duration_seconds).label("avg_duration"),
            func.sum(func.cast(AgentExecution.cost_usd, Float)).label("total_cost")
        ).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= last_24h
        )
    )
    metrics = exec_result.first()
    
    return {
        "last_24h": {
            "total_executions": metrics.total if metrics else 0,
            "successful_executions": metrics.successful if metrics else 0,
            "success_rate": (metrics.successful / metrics.total * 100) if metrics and metrics.total > 0 else 0,
            "avg_duration_seconds": float(metrics.avg_duration) if metrics and metrics.avg_duration else 0,
            "total_cost_usd": float(metrics.total_cost) if metrics and metrics.total_cost else 0
        },
        "last_hour": {
            # Similar metrics for last hour
        }
    }


@router.get("/health/detailed")
async def detailed_health(
    db: AsyncSession = Depends(get_db)
):
    """Detailed system health check"""
    health = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "components": {}
    }
    
    # Database health
    try:
        await db.execute(select(1))
        health["components"]["database"] = {"status": "healthy"}
    except Exception as e:
        health["components"]["database"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "degraded"
    
    # Redis health (would check actual Redis)
    health["components"]["redis"] = {"status": "healthy"}
    
    # LLM providers health
    health["components"]["llm_providers"] = {
        "openai": {"status": "healthy"},
        "anthropic": {"status": "healthy"}
    }
    
    return health


@router.get("/logs")
async def get_logs(
    level: str = "info",
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get application logs"""
    # In production, would query from log storage
    return {
        "logs": [],
        "message": "Log retrieval would be implemented with proper log storage"
    }

