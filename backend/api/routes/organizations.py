"""
Organization management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import re

from core.database import get_db
from models.organization import Organization, OrganizationMember
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class OrganizationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    plan: str = "free"


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    settings: Optional[dict] = None


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    plan: str
    max_agents: int
    max_executions_per_month: int
    created_at: datetime
    
    class Config:
        from_attributes = True


def generate_slug(name: str) -> str:
    """Generate a URL-friendly slug from name"""
    slug = re.sub(r'[^\w\s-]', '', name.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug[:50]


@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_data: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new organization"""
    slug = generate_slug(org_data.name)
    
    # Check if slug exists
    result = await db.execute(
        select(Organization).where(Organization.slug == slug)
    )
    if result.scalar_one_or_none():
        slug = f"{slug}-{int(datetime.utcnow().timestamp())}"
    
    organization = Organization(
        name=org_data.name,
        slug=slug,
        description=org_data.description,
        owner_id=current_user["user_id"],
        plan=org_data.plan,
    )
    db.add(organization)
    await db.commit()
    await db.refresh(organization)
    
    # Add creator as owner
    member = OrganizationMember(
        organization_id=organization.id,
        user_id=current_user["user_id"],
        role="owner",
        is_active=True
    )
    db.add(member)
    await db.commit()
    
    return organization


@router.get("/", response_model=List[OrganizationResponse])
async def list_organizations(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List organizations for current user"""
    # Get organizations where user is a member
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember)
        .where(
            OrganizationMember.user_id == current_user["user_id"],
            OrganizationMember.is_active == True
        )
    )
    organizations = result.scalars().all()
    return organizations


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get organization details"""
    # Verify user is member
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember)
        .where(
            Organization.id == org_id,
            OrganizationMember.user_id == current_user["user_id"],
            OrganizationMember.is_active == True
        )
    )
    organization = result.scalar_one_or_none()
    
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return organization


@router.patch("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: int,
    org_data: OrganizationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update organization (owner/admin only)"""
    # Verify user is owner or admin
    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == current_user["user_id"],
            OrganizationMember.role.in_(["owner", "admin"]),
            OrganizationMember.is_active == True
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owners and admins can update organizations"
        )
    
    result = await db.execute(
        select(Organization).where(Organization.id == org_id)
    )
    organization = result.scalar_one_or_none()
    
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Update fields
    update_data = org_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(organization, field, value)
    
    await db.commit()
    await db.refresh(organization)
    return organization

