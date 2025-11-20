"""
Notification models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel


class Notification(BaseModel):
    """Notification model"""
    __tablename__ = "notifications"
    
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Notification content
    type = Column(String(50), nullable=False)  # info, success, warning, error
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    data = Column(JSON, default=dict)
    
    # Delivery
    channels = Column(JSON, default=list)  # email, sms, push, in_app
    sent_channels = Column(JSON, default=list)
    
    # Status
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    
    # Action
    action_url = Column(String(500), nullable=True)
    action_label = Column(String(100), nullable=True)
    
    # Relationships
    organization = relationship("Organization", back_populates="notifications")


class NotificationPreference(BaseModel):
    """User notification preferences"""
    __tablename__ = "notification_preferences"
    
    user_id = Column(String(255), nullable=False, unique=True, index=True)
    
    # Channel preferences
    email_enabled = Column(Boolean, default=True)
    sms_enabled = Column(Boolean, default=False)
    push_enabled = Column(Boolean, default=True)
    in_app_enabled = Column(Boolean, default=True)
    
    # Type preferences
    preferences = Column(JSON, default=dict)  # Per-type preferences

