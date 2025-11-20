"""
Organization and team models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel


class Organization(BaseModel):
    """Organization model for multi-tenancy"""
    __tablename__ = "organizations"
    
    name = Column(String(255), nullable=False, index=True)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text)
    
    # Owner
    owner_id = Column(String(255), nullable=False, index=True)
    
    # Settings
    settings = Column(JSON, default=dict)
    plan = Column(String(50), default="free")  # free, starter, professional, business, enterprise
    subscription_status = Column(String(50), default="active")
    
    # Limits
    max_agents = Column(Integer, default=10)
    max_executions_per_month = Column(Integer, default=1000)
    max_team_members = Column(Integer, default=5)
    
    # Metadata
    is_active = Column(Boolean, default=True)
    
    # Relationships
    members = relationship("OrganizationMember", back_populates="organization")
    agents = relationship("Agent", back_populates="organization")
    workflows = relationship("Workflow", back_populates="organization")
    notifications = relationship("Notification", back_populates="organization")
    subscription = relationship("Subscription", back_populates="organization", uselist=False)
    invoices = relationship("Invoice", back_populates="organization")


class OrganizationMember(BaseModel):
    """Organization membership model"""
    __tablename__ = "organization_members"
    
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Role
    role = Column(String(50), default="member")  # owner, admin, member, viewer
    
    # Status
    is_active = Column(Boolean, default=True)
    invited_by = Column(String(255), nullable=True)
    invited_at = Column(DateTime, nullable=True)
    
    # Relationships
    organization = relationship("Organization", back_populates="members")

