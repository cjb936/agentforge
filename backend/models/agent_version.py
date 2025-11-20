"""
Agent versioning and A/B testing models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from core.database import BaseModel


class AgentVersion(BaseModel):
    """Agent version for versioning and A/B testing"""
    __tablename__ = "agent_versions"
    
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, index=True)
    version_number = Column(String(50), nullable=False)  # e.g., "1.0", "2.1"
    
    # Version configuration
    model = Column(String(100))
    temperature = Column(String(10))
    max_tokens = Column(Integer)
    config = Column(JSON, default=dict)
    
    # A/B Testing
    is_active = Column(Boolean, default=False)
    traffic_percentage = Column(Float, default=0.0)  # 0-100
    is_control = Column(Boolean, default=False)  # Control variant
    
    # Performance metrics
    execution_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    avg_response_time = Column(Float, default=0.0)
    avg_cost = Column(Float, default=0.0)
    
    # Relationships
    agent = relationship("Agent", back_populates="versions")
    executions = relationship("AgentExecution", back_populates="version")


class ABTest(BaseModel):
    """A/B test configuration"""
    __tablename__ = "ab_tests"
    
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Test configuration
    control_version_id = Column(Integer, ForeignKey("agent_versions.id"), nullable=False)
    variant_version_id = Column(Integer, ForeignKey("agent_versions.id"), nullable=False)
    
    # Traffic split
    control_traffic = Column(Float, default=50.0)  # Percentage
    variant_traffic = Column(Float, default=50.0)
    
    # Status
    status = Column(String(50), default="draft")  # draft, running, completed, paused
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    
    # Results
    control_metrics = Column(JSON, default=dict)
    variant_metrics = Column(JSON, default=dict)
    winner = Column(String(50), nullable=True)  # control, variant, inconclusive
    
    # Statistical significance
    confidence_level = Column(Float, default=0.95)
    is_significant = Column(Boolean, default=False)

