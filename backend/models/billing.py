"""
Billing and subscription models
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from core.database import BaseModel
from datetime import datetime


class Subscription(BaseModel):
    """Subscription model"""
    __tablename__ = "subscriptions"
    
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Plan details
    plan = Column(String(50), nullable=False)  # free, starter, professional, business, enterprise
    status = Column(String(50), default="active")  # active, cancelled, past_due, trialing
    
    # Billing
    billing_cycle = Column(String(20), default="monthly")  # monthly, annual
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    
    # Dates
    current_period_start = Column(DateTime, nullable=False)
    current_period_end = Column(DateTime, nullable=False)
    cancel_at_period_end = Column(Boolean, default=False)
    cancelled_at = Column(DateTime, nullable=True)
    
    # Payment
    payment_method_id = Column(String(255), nullable=True)
    stripe_subscription_id = Column(String(255), nullable=True, index=True)
    stripe_customer_id = Column(String(255), nullable=True, index=True)
    
    # Relationships
    organization = relationship("Organization", back_populates="subscription")
    invoices = relationship("Invoice", back_populates="subscription")


class Invoice(BaseModel):
    """Invoice model"""
    __tablename__ = "invoices"
    
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Invoice details
    invoice_number = Column(String(100), unique=True, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    tax = Column(Float, default=0.0)
    total = Column(Float, nullable=False)
    
    # Status
    status = Column(String(50), default="draft")  # draft, open, paid, void, uncollectible
    due_date = Column(DateTime, nullable=True)
    paid_at = Column(DateTime, nullable=True)
    
    # Payment
    payment_method = Column(String(50), nullable=True)
    stripe_invoice_id = Column(String(255), nullable=True, index=True)
    
    # Line items
    line_items = Column(JSON, default=list)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="invoices")
    organization = relationship("Organization", back_populates="invoices")


class UsageRecord(BaseModel):
    """Usage tracking for billing"""
    __tablename__ = "usage_records"
    
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Usage details
    metric = Column(String(100), nullable=False)  # executions, storage, api_calls
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, default=0.0)
    
    # Period
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Metadata (renamed from 'metadata' to avoid SQLAlchemy reserved name)
    extra_metadata = Column(JSON, default=dict)

