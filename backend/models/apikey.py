"""
API Key models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel
from datetime import datetime, timedelta
import secrets
import hashlib


class APIKey(BaseModel):
    """API Key model for programmatic access"""
    __tablename__ = "api_keys"
    
    name = Column(String(255), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Relationships
    user = relationship("User", back_populates="api_keys")
    
    # Key details
    key_hash = Column(String(255), nullable=False, unique=True, index=True)
    key_prefix = Column(String(20), nullable=False)  # First 8 chars for display
    last_4_chars = Column(String(4), nullable=False)  # Last 4 chars for display
    
    # Permissions
    scopes = Column(JSON, default=list)  # List of allowed scopes
    allowed_ips = Column(JSON, default=list)  # IP whitelist (optional)
    
    # Status
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=True)
    last_used_at = Column(DateTime, nullable=True)
    usage_count = Column(Integer, default=0)
    
    # Metadata
    description = Column(Text, nullable=True)
    
    @staticmethod
    def generate_key() -> tuple[str, str]:
        """Generate a new API key"""
        key = f"af_{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        return key, key_hash
    
    @staticmethod
    def hash_key(key: str) -> str:
        """Hash an API key"""
        return hashlib.sha256(key.encode()).hexdigest()

