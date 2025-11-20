"""
Search API routes
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func
from typing import Optional

from core.database import get_db
from models.agent import Agent
from models.workflow import Workflow
from models.template import AgentTemplate
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/")
async def search(
    q: str = Query(..., description="Search query"),
    resource_type: Optional[str] = Query(None, description="Filter by type: agent, workflow, template"),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Global search across agents, workflows, and templates"""
    results = {
        "query": q,
        "agents": [],
        "workflows": [],
        "templates": []
    }
    
    search_term = f"%{q}%"
    
    # Search agents
    if not resource_type or resource_type == "agent":
        agents_result = await db.execute(
            select(Agent).where(
                Agent.user_id == current_user["user_id"],
                or_(
                    Agent.name.ilike(search_term),
                    Agent.description.ilike(search_term)
                )
            ).limit(10)
        )
        results["agents"] = [
            {
                "id": a.id,
                "name": a.name,
                "description": a.description,
                "type": "agent"
            }
            for a in agents_result.scalars().all()
        ]
    
    # Search workflows
    if not resource_type or resource_type == "workflow":
        workflows_result = await db.execute(
            select(Workflow).where(
                Workflow.user_id == current_user["user_id"],
                or_(
                    Workflow.name.ilike(search_term),
                    Workflow.description.ilike(search_term)
                )
            ).limit(10)
        )
        results["workflows"] = [
            {
                "id": w.id,
                "name": w.name,
                "description": w.description,
                "type": "workflow"
            }
            for w in workflows_result.scalars().all()
        ]
    
    # Search templates
    if not resource_type or resource_type == "template":
        templates_result = await db.execute(
            select(AgentTemplate).where(
                or_(
                    AgentTemplate.is_public == True,
                    AgentTemplate.author == current_user["user_id"]
                ),
                or_(
                    AgentTemplate.name.ilike(search_term),
                    AgentTemplate.description.ilike(search_term)
                )
            ).limit(10)
        )
        results["templates"] = [
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "type": "template"
            }
            for t in templates_result.scalars().all()
        ]
    
    results["total"] = len(results["agents"]) + len(results["workflows"]) + len(results["templates"])
    
    return results

