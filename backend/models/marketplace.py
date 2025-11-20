"""
Marketplace models for sharing agents and workflows
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from core.database import BaseModel
from datetime import datetime


class MarketplaceListing(BaseModel):
    """Marketplace listing for agents and workflows"""
    __tablename__ = "marketplace_listings"
    
    # Listing info
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    category = Column(String(100), index=True)
    tags = Column(JSON, default=list)
    
    # Resource reference
    resource_type = Column(String(50), nullable=False)  # agent, workflow
    resource_id = Column(Integer, nullable=False)
    resource_version = Column(String(50), default="1.0")
    
    # Author
    author_id = Column(String(255), nullable=False, index=True)
    author_name = Column(String(255))
    
    # Pricing
    is_free = Column(Boolean, default=True)
    price = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    
    # Stats
    download_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    
    # Status
    is_approved = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    screenshots = Column(JSON, default=list)
    documentation = Column(Text, nullable=True)
    changelog = Column(JSON, default=list)


class MarketplaceReview(BaseModel):
    """Review for marketplace listings"""
    __tablename__ = "marketplace_reviews"
    
    listing_id = Column(Integer, ForeignKey("marketplace_listings.id"), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Review content
    rating = Column(Integer, nullable=False)  # 1-5
    title = Column(String(255))
    comment = Column(Text)
    
    # Status
    is_verified_purchase = Column(Boolean, default=False)
    is_helpful_count = Column(Integer, default=0)
    
    # Relationships
    listing = relationship("MarketplaceListing", back_populates="reviews")


# Add back_populates to MarketplaceListing
MarketplaceListing.reviews = relationship("MarketplaceReview", back_populates="listing")


class MarketplaceDownload(BaseModel):
    """Track marketplace downloads"""
    __tablename__ = "marketplace_downloads"
    
    listing_id = Column(Integer, ForeignKey("marketplace_listings.id"), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Download info
    downloaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    installed = Column(Boolean, default=False)
    installed_at = Column(DateTime, nullable=True)

