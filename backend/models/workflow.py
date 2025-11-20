"""
Workflow data models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel


class Workflow(BaseModel):
    """Workflow definition model"""
    __tablename__ = "workflows"
    
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Workflow definition
    steps = Column(JSON, nullable=False)  # Array of workflow steps
    variables = Column(JSON, default=dict)
    conditions = Column(JSON, default=list)
    
    # Status
    status = Column(String(50), default="draft")  # draft, active, archived
    is_active = Column(Boolean, default=False)
    
    # Metadata
    version = Column(Integer, default=1)
    execution_count = Column(Integer, default=0)
    
    # Relationships
    agents = relationship("Agent", back_populates="workflow")
    organization = relationship("Organization", back_populates="workflows")
    shares = relationship("WorkflowShare", back_populates="workflow")


class WorkflowExecution(BaseModel):
    """Workflow execution log"""
    __tablename__ = "workflow_executions"
    
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False, index=True)
    user_id = Column(String(255), nullable=False)
    
    # Execution details
    status = Column(String(50), nullable=False)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Data
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    step_results = Column(JSON, default=list)
    error_message = Column(Text, nullable=True)

