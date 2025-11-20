"""
Analytics and metrics API routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from typing import Optional

from core.database import get_db
from models.agent import Agent, AgentExecution
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/overview")
async def get_analytics_overview(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get analytics overview"""
    since = datetime.utcnow() - timedelta(days=days)
    
    # Total agents
    agents_result = await db.execute(
        select(func.count(Agent.id)).where(Agent.user_id == current_user["user_id"])
    )
    total_agents = agents_result.scalar()
    
    # Active agents
    active_agents_result = await db.execute(
        select(func.count(Agent.id)).where(
            Agent.user_id == current_user["user_id"],
            Agent.is_active == True
        )
    )
    active_agents = active_agents_result.scalar()
    
    # Executions
    executions_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= since
        )
    )
    total_executions = executions_result.scalar()
    
    # Successful executions
    success_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.status == "completed",
            AgentExecution.started_at >= since
        )
    )
    successful_executions = success_result.scalar()
    
    # Calculate success rate
    success_rate = (successful_executions / total_executions * 100) if total_executions > 0 else 0
    
    return {
        "total_agents": total_agents,
        "active_agents": active_agents,
        "total_executions": total_executions,
        "successful_executions": successful_executions,
        "success_rate": round(success_rate, 2),
        "period_days": days
    }


@router.get("/executions")
async def get_execution_analytics(
    days: int = 30,
    agent_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get execution analytics"""
    since = datetime.utcnow() - timedelta(days=days)
    
    query = select(AgentExecution).where(
        AgentExecution.user_id == current_user["user_id"],
        AgentExecution.started_at >= since
    )
    
    if agent_id:
        query = query.where(AgentExecution.agent_id == agent_id)
    
    result = await db.execute(query)
    executions = result.scalars().all()
    
    # Group by status
    status_counts = {}
    for exec in executions:
        status_counts[exec.status] = status_counts.get(exec.status, 0) + 1
    
    return {
        "total": len(executions),
        "by_status": status_counts,
        "period_days": days
    }

