"""
Usage tracking and limits API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from core.database import get_db
from models.agent import AgentExecution
from models.organization import Organization, OrganizationMember
from models.billing import UsageRecord
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/current")
async def get_current_usage(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get current usage for user/organization"""
    # Get organization if exists
    org_result = await db.execute(
        select(Organization).join(OrganizationMember).where(
            OrganizationMember.user_id == current_user["user_id"],
            OrganizationMember.is_active == True
        ).limit(1)
    )
    org = org_result.scalar_one_or_none()
    
    # Get current period usage
    now = datetime.utcnow()
    if org:
        # Get subscription period
        period_start = org.subscription.current_period_start if org.subscription else now - timedelta(days=30)
    else:
        period_start = now - timedelta(days=30)
    
    # Count executions
    exec_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= period_start
        )
    )
    execution_count = exec_result.scalar() or 0
    
    # Get limits
    if org:
        max_executions = org.max_executions_per_month
        max_agents = org.max_agents
    else:
        max_executions = 1000  # Free tier
        max_agents = 10
    
    return {
        "period_start": period_start.isoformat(),
        "executions": {
            "used": execution_count,
            "limit": max_executions,
            "remaining": max(max_executions - execution_count, 0),
            "percentage": (execution_count / max_executions * 100) if max_executions > 0 else 0
        },
        "agents": {
            "limit": max_agents,
            # Would get actual count
        }
    }


@router.get("/history")
async def get_usage_history(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get usage history"""
    since = datetime.utcnow() - timedelta(days=days)
    
    # Get daily execution counts
    exec_result = await db.execute(
        select(
            func.date(AgentExecution.started_at).label("date"),
            func.count(AgentExecution.id).label("count")
        ).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= since
        ).group_by(
            func.date(AgentExecution.started_at)
        ).order_by("date")
    )
    
    daily_usage = [
        {
            "date": row.date.isoformat() if row.date else None,
            "executions": row.count
        }
        for row in exec_result.all()
    ]
    
    return {
        "period_days": days,
        "daily_usage": daily_usage,
        "total_executions": sum(d["executions"] for d in daily_usage)
    }

