"""
Scheduler API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Dict, Any

from core.database import get_db
from models.agent import Agent
from api.routes.auth import get_current_user
from main import scheduler
from sqlalchemy import select

router = APIRouter()


class ScheduleRequest(BaseModel):
    schedule_type: str  # 'interval' or 'cron'
    schedule_config: Dict[str, Any]


@router.post("/agents/{agent_id}/schedule")
async def schedule_agent(
    agent_id: int,
    schedule_data: ScheduleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Schedule an agent for automatic execution"""
    # Verify agent exists and belongs to user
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
    
    if not agent.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Agent must be active to be scheduled"
        )
    
    # Schedule the agent
    await scheduler.schedule_agent(
        agent_id,
        schedule_data.schedule_type,
        schedule_data.schedule_config
    )
    
    # Update agent config
    if not agent.config:
        agent.config = {}
    agent.config["scheduled"] = True
    agent.config["schedule"] = {
        "type": schedule_data.schedule_type,
        "config": schedule_data.schedule_config
    }
    await db.commit()
    
    return {
        "message": "Agent scheduled successfully",
        "agent_id": agent_id,
        "schedule": schedule_data.dict()
    }


@router.delete("/agents/{agent_id}/schedule")
async def unschedule_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Remove an agent from the schedule"""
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
    
    await scheduler.unschedule_agent(agent_id)
    
    # Update agent config
    if agent.config:
        agent.config["scheduled"] = False
        agent.config.pop("schedule", None)
    await db.commit()
    
    return {
        "message": "Agent unscheduled successfully",
        "agent_id": agent_id
    }

