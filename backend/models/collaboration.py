"""
Collaboration models for agents and workflows
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel
from datetime import datetime


class Comment(BaseModel):
    """Comments on agents and workflows"""
    __tablename__ = "comments"
    
    # Resource reference
    resource_type = Column(String(50), nullable=False)  # agent, workflow
    resource_id = Column(Integer, nullable=False, index=True)
    
    # Comment content
    user_id = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    
    # Threading
    parent_comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)
    
    # Status
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(255), nullable=True)
    
    # Reactions
    reactions = Column(JSON, default=dict)  # {emoji: [user_ids]}
    
    # Relationships
    parent = relationship("Comment", remote_side="Comment.id", backref="replies")


class AgentShare(BaseModel):
    """Shared agents with permissions"""
    __tablename__ = "agent_shares"
    
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, index=True)
    shared_with_user_id = Column(String(255), nullable=False, index=True)
    shared_by_user_id = Column(String(255), nullable=False)
    
    # Permissions
    can_view = Column(Boolean, default=True)
    can_edit = Column(Boolean, default=False)
    can_execute = Column(Boolean, default=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    shared_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    agent = relationship("Agent", back_populates="shares")


class WorkflowShare(BaseModel):
    """Shared workflows with permissions"""
    __tablename__ = "workflow_shares"
    
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False, index=True)
    shared_with_user_id = Column(String(255), nullable=False, index=True)
    shared_by_user_id = Column(String(255), nullable=False)
    
    # Permissions
    can_view = Column(Boolean, default=True)
    can_edit = Column(Boolean, default=False)
    can_execute = Column(Boolean, default=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    shared_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="shares")

