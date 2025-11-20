"""
AI-powered insights and recommendations
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, Float
from datetime import datetime, timedelta

from core.database import get_db
from models.agent import Agent, AgentExecution
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/agents/{agent_id}/insights")
async def get_agent_insights(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get AI-powered insights for an agent"""
    # Verify agent access
    result = await db.execute(
        select(Agent).where(
            Agent.id == agent_id,
            Agent.user_id == current_user["user_id"]
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        return {"error": "Agent not found"}
    
    # Get execution stats
    since = datetime.utcnow() - timedelta(days=30)
    exec_result = await db.execute(
        select(
            func.count(AgentExecution.id).label("total"),
            func.avg(AgentExecution.duration_seconds).label("avg_duration"),
            func.sum(func.cast(AgentExecution.cost_usd, Float)).label("total_cost")
        ).where(
            AgentExecution.agent_id == agent_id,
            AgentExecution.started_at >= since
        )
    )
    stats = exec_result.first()
    
    insights = []
    
    # Generate insights
    if stats and stats.total > 0:
        if stats.avg_duration and stats.avg_duration > 20:
            insights.append({
                "type": "performance",
                "severity": "medium",
                "title": "Slow Execution",
                "message": f"Average execution time is {stats.avg_duration:.1f}s. Consider optimizing prompts.",
                "recommendation": "Review prompt length and complexity"
            })
        
        if stats.total_cost and stats.total_cost > 10:
            insights.append({
                "type": "cost",
                "severity": "low",
                "title": "Cost Optimization Opportunity",
                "message": f"Total cost is ${stats.total_cost:.2f} this month.",
                "recommendation": "Consider using GPT-3.5 for simpler tasks"
            })
    
    # Model-specific insights
    if agent.model.startswith("gpt-4"):
        insights.append({
            "type": "optimization",
            "severity": "low",
            "title": "Model Selection",
            "message": "GPT-4 is powerful but expensive. Consider GPT-3.5 for cost savings.",
            "recommendation": "Test with gpt-3.5-turbo for similar results at lower cost"
        })
    
    return {
        "agent_id": agent_id,
        "insights": insights,
        "stats": {
            "total_executions": stats.total if stats else 0,
            "avg_duration": float(stats.avg_duration) if stats and stats.avg_duration else 0,
            "total_cost": float(stats.total_cost) if stats and stats.total_cost else 0
        }
    }


@router.get("/recommendations")
async def get_recommendations(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get personalized recommendations"""
    recommendations = []
    
    # Get user's agents
    agents_result = await db.execute(
        select(Agent).where(Agent.user_id == current_user["user_id"])
    )
    agents = agents_result.scalars().all()
    
    if len(agents) == 0:
        recommendations.append({
            "type": "onboarding",
            "title": "Create Your First Agent",
            "message": "Get started by creating your first AI agent",
            "action": "create_agent",
            "priority": "high"
        })
    elif len(agents) < 3:
        recommendations.append({
            "type": "growth",
            "title": "Explore Templates",
            "message": "Check out pre-built agent templates to get started quickly",
            "action": "browse_templates",
            "priority": "medium"
        })
    
    # Check for inactive agents
    inactive_count = sum(1 for a in agents if not a.is_active)
    if inactive_count > 0:
        recommendations.append({
            "type": "optimization",
            "title": "Activate Inactive Agents",
            "message": f"You have {inactive_count} inactive agents. Consider activating or archiving them.",
            "action": "review_agents",
            "priority": "low"
        })
    
    return {
        "recommendations": recommendations,
        "count": len(recommendations)
    }

