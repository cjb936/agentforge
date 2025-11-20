"""
Integration data models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text
from core.database import BaseModel


class Integration(BaseModel):
    """Integration configuration model"""
    __tablename__ = "integrations"
    
    name = Column(String(255), nullable=False, index=True)
    type = Column(String(100), nullable=False, index=True)  # email, crm, database, api, etc.
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(String(255), index=True)
    
    # Configuration
    config = Column(JSON, nullable=False)  # Encrypted credentials and settings
    is_active = Column(Boolean, default=True)
    
    # Status
    last_synced_at = Column(DateTime, nullable=True)
    sync_status = Column(String(50), default="pending")
    error_message = Column(Text, nullable=True)
    
    # Metadata
    usage_count = Column(Integer, default=0)

