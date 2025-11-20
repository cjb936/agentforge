"""
Activity feed API routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timedelta

from core.database import get_db
from models.agent import AgentExecution
from models.workflow import WorkflowExecution
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/feed")
async def get_activity_feed(
    days: int = 7,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get activity feed for current user"""
    since = datetime.utcnow() - timedelta(days=days)
    
    activities = []
    
    # Get agent executions
    agents_result = await db.execute(
        select(AgentExecution).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= since
        ).order_by(desc(AgentExecution.started_at)).limit(limit)
    )
    
    for execution in agents_result.scalars().all():
        activities.append({
            "type": "agent_execution",
            "id": execution.id,
            "resource_id": execution.agent_id,
            "status": execution.status,
            "timestamp": execution.started_at.isoformat(),
            "message": f"Agent execution {execution.status}"
        })
    
    # Get workflow executions
    workflows_result = await db.execute(
        select(WorkflowExecution).where(
            WorkflowExecution.user_id == current_user["user_id"],
            WorkflowExecution.started_at >= since
        ).order_by(desc(WorkflowExecution.started_at)).limit(limit)
    )
    
    for execution in workflows_result.scalars().all():
        activities.append({
            "type": "workflow_execution",
            "id": execution.id,
            "resource_id": execution.workflow_id,
            "status": execution.status,
            "timestamp": execution.started_at.isoformat(),
            "message": f"Workflow execution {execution.status}"
        })
    
    # Sort by timestamp
    activities.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {
        "activities": activities[:limit],
        "total": len(activities)
    }

