"""
Agent optimization API routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.optimizer import AgentOptimizer
from api.routes.auth import get_current_user

router = APIRouter()
optimizer = AgentOptimizer()


@router.get("/agents/{agent_id}/analyze")
async def analyze_agent(
    agent_id: int,
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Analyze agent performance and get suggestions"""
    analysis = await optimizer.analyze_agent(agent_id, db, days)
    return analysis


@router.get("/agents/{agent_id}/recommendations")
async def get_recommendations(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get optimization recommendations for an agent"""
    recommendations = await optimizer.get_optimization_recommendations(agent_id, db)
    return {
        "agent_id": agent_id,
        "recommendations": recommendations,
        "count": len(recommendations)
    }

