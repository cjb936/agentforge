"""
Agent template models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text
from core.database import BaseModel


class AgentTemplate(BaseModel):
    """Pre-built agent templates"""
    __tablename__ = "agent_templates"
    
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    category = Column(String(100), index=True)  # customer-support, data-analysis, etc.
    
    # Template configuration
    agent_config = Column(JSON, nullable=False)  # Agent configuration
    workflow_steps = Column(JSON, nullable=True)  # Optional workflow steps
    required_integrations = Column(JSON, default=list)  # Required integrations
    
    # Metadata
    author = Column(String(255))
    version = Column(Integer, default=1)
    is_public = Column(Boolean, default=False)
    usage_count = Column(Integer, default=0)
    
    # Tags for searchability
    tags = Column(JSON, default=list)

