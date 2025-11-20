"""
Collaboration API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.collaboration import Comment, AgentShare, WorkflowShare
from models.agent import Agent
from models.workflow import Workflow
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class CommentCreate(BaseModel):
    resource_type: str
    resource_id: int
    content: str
    parent_comment_id: Optional[int] = None


class ShareCreate(BaseModel):
    shared_with_user_id: str
    can_view: bool = True
    can_edit: bool = False
    can_execute: bool = False


@router.post("/comments", status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment_data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a comment on an agent or workflow"""
    # Verify resource exists and user has access
    if comment_data.resource_type == "agent":
        result = await db.execute(
            select(Agent).where(Agent.id == comment_data.resource_id)
        )
        resource = result.scalar_one_or_none()
    else:
        result = await db.execute(
            select(Workflow).where(Workflow.id == comment_data.resource_id)
        )
        resource = result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    
    comment = Comment(
        resource_type=comment_data.resource_type,
        resource_id=comment_data.resource_id,
        user_id=current_user["user_id"],
        content=comment_data.content,
        parent_comment_id=comment_data.parent_comment_id
    )
    
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    
    return {
        "message": "Comment created",
        "comment_id": comment.id
    }


@router.get("/comments/{resource_type}/{resource_id}")
async def list_comments(
    resource_type: str,
    resource_id: int,
    db: AsyncSession = Depends(get_db)
):
    """List comments for a resource"""
    result = await db.execute(
        select(Comment).where(
            Comment.resource_type == resource_type,
            Comment.resource_id == resource_id,
            Comment.parent_comment_id.is_(None)  # Top-level comments only
        ).order_by(Comment.created_at.desc())
    )
    comments = result.scalars().all()
    
    return [
        {
            "id": c.id,
            "user_id": c.user_id,
            "content": c.content,
            "created_at": c.created_at.isoformat(),
            "is_resolved": c.is_resolved,
            "reactions": c.reactions
        }
        for c in comments
    ]


@router.post("/agents/{agent_id}/share")
async def share_agent(
    agent_id: int,
    share_data: ShareCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Share an agent with another user"""
    # Verify agent exists and user owns it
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
    
    # Check if already shared
    existing = await db.execute(
        select(AgentShare).where(
            AgentShare.agent_id == agent_id,
            AgentShare.shared_with_user_id == share_data.shared_with_user_id,
            AgentShare.is_active == True
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Agent already shared with this user"
        )
    
    share = AgentShare(
        agent_id=agent_id,
        shared_with_user_id=share_data.shared_with_user_id,
        shared_by_user_id=current_user["user_id"],
        can_view=share_data.can_view,
        can_edit=share_data.can_edit,
        can_execute=share_data.can_execute
    )
    
    db.add(share)
    await db.commit()
    
    return {
        "message": "Agent shared successfully",
        "share_id": share.id
    }


@router.get("/agents/shared")
async def list_shared_agents(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List agents shared with current user"""
    result = await db.execute(
        select(AgentShare, Agent).join(Agent).where(
            AgentShare.shared_with_user_id == current_user["user_id"],
            AgentShare.is_active == True
        )
    )
    shares = result.all()
    
    return [
        {
            "agent_id": share.Agent.id,
            "agent_name": share.Agent.name,
            "shared_by": share.AgentShare.shared_by_user_id,
            "permissions": {
                "can_view": share.AgentShare.can_view,
                "can_edit": share.AgentShare.can_edit,
                "can_execute": share.AgentShare.can_execute
            },
            "shared_at": share.AgentShare.shared_at.isoformat()
        }
        for share in shares
    ]

