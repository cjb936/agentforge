"""
Agent template API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.template import AgentTemplate
from models.agent import Agent
from api.routes.auth import get_current_user
from sqlalchemy import select, or_

router = APIRouter()


class TemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    agent_config: dict
    workflow_steps: Optional[List[dict]] = None
    required_integrations: Optional[List[str]] = []
    tags: Optional[List[str]] = []


class TemplateResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    category: Optional[str]
    usage_count: int
    tags: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_data: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new agent template"""
    template = AgentTemplate(
        name=template_data.name,
        description=template_data.description,
        category=template_data.category,
        agent_config=template_data.agent_config,
        workflow_steps=template_data.workflow_steps or [],
        required_integrations=template_data.required_integrations or [],
        tags=template_data.tags or [],
        author=current_user["user_id"],
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return template


@router.get("/", response_model=List[TemplateResponse])
async def list_templates(
    category: Optional[str] = None,
    search: Optional[str] = None,
    public_only: bool = True,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List available templates"""
    query = select(AgentTemplate)
    
    if public_only:
        query = query.where(AgentTemplate.is_public == True)
    else:
        # Include user's own templates
        query = query.where(
            or_(
                AgentTemplate.is_public == True,
                AgentTemplate.author == current_user["user_id"]
            )
        )
    
    if category:
        query = query.where(AgentTemplate.category == category)
    
    if search:
        query = query.where(
            or_(
                AgentTemplate.name.ilike(f"%{search}%"),
                AgentTemplate.description.ilike(f"%{search}%")
            )
        )
    
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    templates = result.scalars().all()
    return templates


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific template"""
    result = await db.execute(
        select(AgentTemplate).where(AgentTemplate.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return template


@router.post("/{template_id}/create-agent")
async def create_agent_from_template(
    template_id: int,
    agent_name: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create an agent from a template"""
    # Get template
    result = await db.execute(
        select(AgentTemplate).where(AgentTemplate.id == template_id)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Create agent from template
    agent_config = template.agent_config
    agent = Agent(
        name=agent_name,
        description=template.description,
        user_id=current_user["user_id"],
        model=agent_config.get("model", "gpt-4-turbo-preview"),
        config=agent_config,
        integrations=template.required_integrations or [],
    )
    
    db.add(agent)
    
    # Increment template usage
    template.usage_count += 1
    
    await db.commit()
    await db.refresh(agent)
    
    return {
        "message": "Agent created from template",
        "agent_id": agent.id,
        "agent_name": agent.name
    }


@router.get("/categories/list")
async def list_categories():
    """Get list of available template categories"""
    return {
        "categories": [
            {
                "id": "customer-support",
                "name": "Customer Support",
                "description": "Agents for handling customer inquiries",
                "icon": "💬"
            },
            {
                "id": "data-analysis",
                "name": "Data Analysis",
                "description": "Agents for analyzing and processing data",
                "icon": "📊"
            },
            {
                "id": "content-generation",
                "name": "Content Generation",
                "description": "Agents for creating content",
                "icon": "✍️"
            },
            {
                "id": "automation",
                "name": "Automation",
                "description": "Agents for automating workflows",
                "icon": "⚙️"
            },
            {
                "id": "notifications",
                "name": "Notifications",
                "description": "Agents for sending notifications",
                "icon": "🔔"
            },
            {
                "id": "integration",
                "name": "Integration",
                "description": "Agents for integrating systems",
                "icon": "🔌"
            }
        ]
    }

