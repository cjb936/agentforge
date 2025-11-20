"""
Agent versioning and A/B testing API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.agent import Agent
from models.agent_version import AgentVersion, ABTest
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class VersionCreate(BaseModel):
    version_number: str
    model: Optional[str] = None
    temperature: Optional[str] = None
    max_tokens: Optional[int] = None
    config: Optional[dict] = {}


class ABTestCreate(BaseModel):
    name: str
    description: Optional[str] = None
    control_version_id: int
    variant_version_id: int
    control_traffic: float = 50.0
    variant_traffic: float = 50.0


@router.post("/agents/{agent_id}/versions", status_code=status.HTTP_201_CREATED)
async def create_version(
    agent_id: int,
    version_data: VersionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new version of an agent"""
    # Verify agent exists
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
    
    # Create version based on current agent config
    version = AgentVersion(
        agent_id=agent_id,
        version_number=version_data.version_number,
        model=version_data.model or agent.model,
        temperature=version_data.temperature or agent.temperature,
        max_tokens=version_data.max_tokens or agent.max_tokens,
        config=version_data.config or agent.config,
    )
    
    db.add(version)
    await db.commit()
    await db.refresh(version)
    
    return {
        "message": "Version created successfully",
        "version_id": version.id,
        "version_number": version.version_number
    }


@router.get("/agents/{agent_id}/versions")
async def list_versions(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all versions of an agent"""
    # Verify agent exists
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
    
    result = await db.execute(
        select(AgentVersion).where(AgentVersion.agent_id == agent_id)
    )
    versions = result.scalars().all()
    
    return versions


@router.post("/agents/{agent_id}/ab-tests", status_code=status.HTTP_201_CREATED)
async def create_ab_test(
    agent_id: int,
    test_data: ABTestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create an A/B test for an agent"""
    # Verify agent exists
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
    
    # Verify versions exist
    result = await db.execute(
        select(AgentVersion).where(
            AgentVersion.id.in_([test_data.control_version_id, test_data.variant_version_id]),
            AgentVersion.agent_id == agent_id
        )
    )
    versions = result.scalars().all()
    
    if len(versions) != 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both versions must exist and belong to this agent"
        )
    
    ab_test = ABTest(
        agent_id=agent_id,
        name=test_data.name,
        description=test_data.description,
        control_version_id=test_data.control_version_id,
        variant_version_id=test_data.variant_version_id,
        control_traffic=test_data.control_traffic,
        variant_traffic=test_data.variant_traffic,
        status="draft"
    )
    
    db.add(ab_test)
    await db.commit()
    await db.refresh(ab_test)
    
    return {
        "message": "A/B test created successfully",
        "test_id": ab_test.id,
        "test_name": ab_test.name
    }


@router.post("/ab-tests/{test_id}/start")
async def start_ab_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Start an A/B test"""
    result = await db.execute(
        select(ABTest).where(ABTest.id == test_id)
    )
    test = result.scalar_one_or_none()
    
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="A/B test not found"
        )
    
    # Verify user owns the agent
    result = await db.execute(
        select(Agent).where(
            Agent.id == test.agent_id,
            Agent.user_id == current_user["user_id"]
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    test.status = "running"
    test.start_date = datetime.utcnow()
    
    await db.commit()
    
    return {
        "message": "A/B test started",
        "test_id": test_id
    }

