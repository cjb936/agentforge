"""
Agent management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.agent import Agent, AgentExecution
from api.routes.auth import get_current_user
from agent_engine.executor import AgentExecutor

router = APIRouter()


class AgentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    workflow_id: Optional[int] = None
    model: str = "gpt-4-turbo-preview"
    config: dict = {}
    triggers: List[dict] = []
    integrations: List[str] = []


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    is_active: Optional[bool] = None
    config: Optional[dict] = None


class AgentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: str
    is_active: bool
    model: str
    execution_count: int
    success_count: int
    error_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new AI agent"""
    agent = Agent(
        name=agent_data.name,
        description=agent_data.description,
        user_id=current_user["user_id"],
        workflow_id=agent_data.workflow_id,
        model=agent_data.model,
        config=agent_data.config,
        triggers=agent_data.triggers,
        integrations=agent_data.integrations,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent


@router.get("/", response_model=List[AgentResponse])
async def list_agents(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all agents for the current user"""
    from sqlalchemy import select
    
    query = select(Agent).where(Agent.user_id == current_user["user_id"])
    
    if status_filter:
        query = query.where(Agent.status == status_filter)
    
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    agents = result.scalars().all()
    return agents


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get a specific agent"""
    from sqlalchemy import select
    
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
    
    return agent


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: int,
    agent_data: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update an agent"""
    from sqlalchemy import select
    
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
    
    # Update fields
    update_data = agent_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    
    await db.commit()
    await db.refresh(agent)
    return agent


@router.post("/{agent_id}/execute", status_code=status.HTTP_202_ACCEPTED)
async def execute_agent(
    agent_id: int,
    input_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Execute an agent"""
    from sqlalchemy import select
    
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
            detail="Agent is not active"
        )
    
    # Create execution record
    execution = AgentExecution(
        agent_id=agent.id,
        user_id=current_user["user_id"],
        status="running",
        input_data=input_data,
    )
    db.add(execution)
    await db.commit()
    
    # Execute agent asynchronously
    executor = AgentExecutor()
    # Note: For production, consider using background tasks (Celery) for long-running agents
    # Example: execute_agent_task.delay(agent.id, input_data)
    # For now, executing synchronously but this can be made async
    result = await executor.execute(agent, input_data)
    
    # Update execution
    execution.status = "completed" if result["success"] else "failed"
    execution.output_data = result.get("output", {})
    execution.error_message = result.get("error")
    execution.completed_at = datetime.utcnow()
    
    await db.commit()
    
    return {
        "execution_id": execution.id,
        "status": execution.status,
        "result": result
    }


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete an agent"""
    from sqlalchemy import select, delete
    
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
    
    await db.delete(agent)
    await db.commit()
    return None

