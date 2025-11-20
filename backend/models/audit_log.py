"""
Audit log model
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from core.database import BaseModel


class AuditLog(BaseModel):
    """Audit log for tracking all actions"""
    __tablename__ = "audit_logs"
    
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Action details
    action = Column(String(100), nullable=False, index=True)  # create, update, delete, execute, etc.
    resource_type = Column(String(50), nullable=False, index=True)  # agent, workflow, etc.
    resource_id = Column(Integer, nullable=True, index=True)
    
    # Details
    details = Column(JSON, default=dict)
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    
    # Status
    status = Column(String(50), default="success")  # success, failure
    error_message = Column(Text, nullable=True)

