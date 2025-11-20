"""
Advanced analytics and reporting API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, Integer, Float
from datetime import datetime, timedelta
from typing import Optional, List
import structlog

from core.database import get_db
from models.agent import Agent, AgentExecution
from models.workflow import WorkflowExecution
from api.routes.auth import get_current_user

router = APIRouter()
logger = structlog.get_logger()


@router.get("/reports/execution-trends")
async def get_execution_trends(
    days: int = 30,
    agent_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get execution trends over time"""
    since = datetime.utcnow() - timedelta(days=days)
    
    query = select(
        func.date(AgentExecution.started_at).label("date"),
        func.count(AgentExecution.id).label("count"),
        func.sum(func.cast(AgentExecution.status == "completed", Integer)).label("successful"),
        func.avg(AgentExecution.duration_seconds).label("avg_duration")
    ).where(
        AgentExecution.user_id == current_user["user_id"],
        AgentExecution.started_at >= since
    )
    
    if agent_id:
        query = query.where(AgentExecution.agent_id == agent_id)
    
    query = query.group_by(func.date(AgentExecution.started_at)).order_by("date")
    
    result = await db.execute(query)
    rows = result.all()
    
    return {
        "period_days": days,
        "trends": [
            {
                "date": row.date.isoformat() if row.date else None,
                "total": row.count,
                "successful": row.successful or 0,
                "failed": row.count - (row.successful or 0),
                "avg_duration_seconds": float(row.avg_duration) if row.avg_duration else 0
            }
            for row in rows
        ]
    }


@router.get("/reports/cost-analysis")
async def get_cost_analysis(
    days: int = 30,
    agent_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get cost analysis by agent and model"""
    since = datetime.utcnow() - timedelta(days=days)
    
    query = select(
        Agent.name.label("agent_name"),
        Agent.model.label("model"),
        func.count(AgentExecution.id).label("executions"),
        func.sum(func.cast(AgentExecution.cost_usd, Float)).label("total_cost"),
        func.avg(func.cast(AgentExecution.cost_usd, Float)).label("avg_cost")
    ).join(
        Agent, AgentExecution.agent_id == Agent.id
    ).where(
        AgentExecution.user_id == current_user["user_id"],
        AgentExecution.started_at >= since,
        AgentExecution.cost_usd.isnot(None)
    )
    
    if agent_id:
        query = query.where(AgentExecution.agent_id == agent_id)
    
    query = query.group_by(Agent.id, Agent.name, Agent.model)
    
    result = await db.execute(query)
    rows = result.all()
    
    total_cost = sum(float(row.total_cost or 0) for row in rows)
    
    return {
        "period_days": days,
        "total_cost": total_cost,
        "by_agent": [
            {
                "agent_name": row.agent_name,
                "model": row.model,
                "executions": row.executions,
                "total_cost": float(row.total_cost or 0),
                "avg_cost": float(row.avg_cost or 0)
            }
            for row in rows
        ]
    }


@router.get("/reports/performance-metrics")
async def get_performance_metrics(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get comprehensive performance metrics"""
    since = datetime.utcnow() - timedelta(days=days)
    
    # Overall metrics
    total_executions = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= since
        )
    )
    total = total_executions.scalar() or 0
    
    successful_executions = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.status == "completed",
            AgentExecution.started_at >= since
        )
    )
    successful = successful_executions.scalar() or 0
    
    # Average duration
    avg_duration = await db.execute(
        select(func.avg(AgentExecution.duration_seconds)).where(
            AgentExecution.user_id == current_user["user_id"],
            AgentExecution.started_at >= since,
            AgentExecution.duration_seconds.isnot(None)
        )
    )
    avg_dur = avg_duration.scalar() or 0
    
    # Top performing agents
    top_agents_query = select(
        Agent.name,
        func.count(AgentExecution.id).label("executions"),
        func.sum(func.cast(AgentExecution.status == "completed", Integer)).label("successful")
    ).join(
        Agent, AgentExecution.agent_id == Agent.id
    ).where(
        AgentExecution.user_id == current_user["user_id"],
        AgentExecution.started_at >= since
    ).group_by(
        Agent.id, Agent.name
    ).order_by(
        func.count(AgentExecution.id).desc()
    ).limit(10)
    
    top_agents_result = await db.execute(top_agents_query)
    top_agents = top_agents_result.all()
    
    return {
        "period_days": days,
        "overall": {
            "total_executions": total,
            "successful_executions": successful,
            "failed_executions": total - successful,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "avg_duration_seconds": float(avg_dur)
        },
        "top_agents": [
            {
                "name": row.name,
                "executions": row.executions,
                "successful": row.successful or 0,
                "success_rate": ((row.successful or 0) / row.executions * 100) if row.executions > 0 else 0
            }
            for row in top_agents
        ]
    }


@router.get("/reports/usage-by-time")
async def get_usage_by_time(
    days: int = 7,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get usage patterns by hour of day"""
    since = datetime.utcnow() - timedelta(days=days)
    
    query = select(
        func.extract("hour", AgentExecution.started_at).label("hour"),
        func.count(AgentExecution.id).label("count")
    ).where(
        AgentExecution.user_id == current_user["user_id"],
        AgentExecution.started_at >= since
    ).group_by(
        func.extract("hour", AgentExecution.started_at)
    ).order_by("hour")
    
    result = await db.execute(query)
    rows = result.all()
    
    # Create full 24-hour array
    hourly_usage = {int(row.hour): row.count for row in rows}
    full_day = [{"hour": h, "count": hourly_usage.get(h, 0)} for h in range(24)]
    
    return {
        "period_days": days,
        "hourly_usage": full_day,
        "peak_hour": max(full_day, key=lambda x: x["count"])["hour"] if full_day else None
    }

