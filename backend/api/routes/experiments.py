"""
A/B Testing and Experiments API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from core.database import get_db
from models.agent import Agent, AgentVersion
from models.agent_execution import AgentExecution
from api.routes.auth import get_current_user
from sqlalchemy import select, func

router = APIRouter()


class ExperimentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    agent_version_ids: List[int]
    traffic_split: Dict[str, float]  # {version_id: percentage}
    duration_days: int = 7
    success_metric: str = "completion_rate"  # completion_rate, avg_duration, cost


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_experiment(
    experiment_data: ExperimentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create an A/B test experiment"""
    # Verify all agent versions exist and belong to user
    for version_id in experiment_data.agent_version_ids:
        result = await db.execute(
            select(AgentVersion).join(Agent).where(
                AgentVersion.id == version_id,
                Agent.user_id == current_user["user_id"]
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent version {version_id} not found"
            )
    
    # Verify traffic split adds up to 100%
    total_split = sum(experiment_data.traffic_split.values())
    if abs(total_split - 100.0) > 0.01:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Traffic split must sum to 100%"
        )
    
    # Create experiment record (would be in models/experiment.py in production)
    experiment = {
        "name": experiment_data.name,
        "description": experiment_data.description,
        "agent_version_ids": experiment_data.agent_version_ids,
        "traffic_split": experiment_data.traffic_split,
        "duration_days": experiment_data.duration_days,
        "success_metric": experiment_data.success_metric,
        "status": "running",
        "created_at": datetime.utcnow(),
        "user_id": current_user["user_id"]
    }
    
    return {
        "message": "Experiment created",
        "experiment": experiment
    }


@router.get("/{experiment_id}/results")
async def get_experiment_results(
    experiment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get experiment results"""
    # In production, this would query Experiment and Execution tables
    # For now, return mock structure
    
    return {
        "experiment_id": experiment_id,
        "status": "running",
        "results": {
            "version_1": {
                "executions": 150,
                "success_rate": 0.95,
                "avg_duration": 2.3,
                "total_cost": 12.50
            },
            "version_2": {
                "executions": 150,
                "success_rate": 0.92,
                "avg_duration": 2.5,
                "total_cost": 13.20
            }
        },
        "winner": "version_1",
        "confidence": 0.87
    }


@router.post("/{experiment_id}/stop")
async def stop_experiment(
    experiment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Stop an experiment"""
    return {
        "message": "Experiment stopped",
        "experiment_id": experiment_id,
        "final_results": "available"
    }

