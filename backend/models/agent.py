"""
Agent data models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel
from datetime import datetime


class Agent(BaseModel):
    """AI Agent model"""
    __tablename__ = "agents"
    
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Agent configuration
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=True)
    model = Column(String(100), default="gpt-4-turbo-preview")
    temperature = Column(String(10), default="0.7")
    max_tokens = Column(Integer, default=2000)
    
    # Agent state
    status = Column(String(50), default="draft")  # draft, active, paused, archived
    is_active = Column(Boolean, default=False)
    
    # Configuration
    config = Column(JSON, default=dict)
    triggers = Column(JSON, default=list)
    integrations = Column(JSON, default=list)
    
    # Metadata
    last_executed_at = Column(DateTime, nullable=True)
    execution_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="agents")
    executions = relationship("AgentExecution", back_populates="agent")
    organization = relationship("Organization", back_populates="agents")
    versions = relationship("AgentVersion", back_populates="agent")
    shares = relationship("AgentShare", back_populates="agent")


class AgentExecution(BaseModel):
    """Agent execution log"""
    __tablename__ = "agent_executions"
    
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, index=True)
    version_id = Column(Integer, ForeignKey("agent_versions.id"), nullable=True, index=True)
    user_id = Column(String(255), nullable=False)
    
    # Execution details
    status = Column(String(50), nullable=False)  # running, completed, failed, cancelled
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Input/Output
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    
    # Metrics
    tokens_used = Column(Integer, default=0)
    cost_usd = Column(String(20), nullable=True)
    
    # Relationships
    agent = relationship("Agent", back_populates="executions")
    version = relationship("AgentVersion", back_populates="executions")

