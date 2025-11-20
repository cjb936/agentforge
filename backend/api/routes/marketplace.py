"""
Marketplace API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.marketplace import MarketplaceListing, MarketplaceReview, MarketplaceDownload
from models.agent import Agent
from models.workflow import Workflow
from api.routes.auth import get_current_user
from sqlalchemy import select, func

router = APIRouter()


class ListingCreate(BaseModel):
    name: str
    description: str
    category: str
    tags: List[str] = []
    resource_type: str  # agent or workflow
    resource_id: int
    is_free: bool = True
    price: float = 0.0
    screenshots: List[str] = []
    documentation: Optional[str] = None


@router.post("/listings", status_code=status.HTTP_201_CREATED)
async def create_listing(
    listing_data: ListingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a marketplace listing"""
    # Verify resource exists and belongs to user
    if listing_data.resource_type == "agent":
        result = await db.execute(
            select(Agent).where(
                Agent.id == listing_data.resource_id,
                Agent.user_id == current_user["user_id"]
            )
        )
        resource = result.scalar_one_or_none()
    else:
        result = await db.execute(
            select(Workflow).where(
                Workflow.id == listing_data.resource_id,
                Workflow.user_id == current_user["user_id"]
            )
        )
        resource = result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    
    listing = MarketplaceListing(
        name=listing_data.name,
        description=listing_data.description,
        category=listing_data.category,
        tags=listing_data.tags,
        resource_type=listing_data.resource_type,
        resource_id=listing_data.resource_id,
        author_id=current_user["user_id"],
        author_name=current_user.get("name", "Unknown"),
        is_free=listing_data.is_free,
        price=listing_data.price,
        screenshots=listing_data.screenshots,
        documentation=listing_data.documentation,
        is_approved=False,  # Requires approval
    )
    
    db.add(listing)
    await db.commit()
    await db.refresh(listing)
    
    return {
        "message": "Listing created and pending approval",
        "listing_id": listing.id
    }


@router.get("/listings")
async def list_marketplace(
    category: Optional[str] = None,
    search: Optional[str] = None,
    featured_only: bool = False,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Browse marketplace listings"""
    query = select(MarketplaceListing).where(
        MarketplaceListing.is_active == True,
        MarketplaceListing.is_approved == True
    )
    
    if category:
        query = query.where(MarketplaceListing.category == category)
    
    if featured_only:
        query = query.where(MarketplaceListing.is_featured == True)
    
    if search:
        query = query.where(
            func.or_(
                MarketplaceListing.name.ilike(f"%{search}%"),
                MarketplaceListing.description.ilike(f"%{search}%")
            )
        )
    
    query = query.order_by(MarketplaceListing.download_count.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    listings = result.scalars().all()
    
    return listings


@router.post("/listings/{listing_id}/download")
async def download_listing(
    listing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Download a marketplace listing"""
    result = await db.execute(
        select(MarketplaceListing).where(
            MarketplaceListing.id == listing_id,
            MarketplaceListing.is_active == True,
            MarketplaceListing.is_approved == True
        )
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Listing not found"
        )
    
    # Record download
    download = MarketplaceDownload(
        listing_id=listing_id,
        user_id=current_user["user_id"]
    )
    db.add(download)
    
    # Increment download count
    listing.download_count += 1
    
    await db.commit()
    
    # Get resource data for import
    if listing.resource_type == "agent":
        result = await db.execute(
            select(Agent).where(Agent.id == listing.resource_id)
        )
        resource = result.scalar_one_or_none()
    else:
        result = await db.execute(
            select(Workflow).where(Workflow.id == listing.resource_id)
        )
        resource = result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    
    return {
        "message": "Downloaded successfully",
        "resource_type": listing.resource_type,
        "resource_data": {
            "name": resource.name,
            "description": resource.description,
            # Include full resource data for import
        }
    }

