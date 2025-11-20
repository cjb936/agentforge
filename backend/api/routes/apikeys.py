"""
API Key management routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
import hashlib
import secrets

from core.database import get_db
from models.apikey import APIKey
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class APIKeyCreate(BaseModel):
    name: str
    description: Optional[str] = None
    scopes: List[str] = []
    expires_in_days: Optional[int] = None
    allowed_ips: Optional[List[str]] = []


class APIKeyResponse(BaseModel):
    id: int
    name: str
    key_prefix: str
    last_4_chars: str
    scopes: List[str]
    is_active: bool
    expires_at: Optional[datetime]
    last_used_at: Optional[datetime]
    usage_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class APIKeyWithSecret(BaseModel):
    id: int
    name: str
    key: str  # Only shown once on creation
    scopes: List[str]
    expires_at: Optional[datetime]
    created_at: datetime


@router.post("/", response_model=APIKeyWithSecret, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    key_data: APIKeyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new API key"""
    # Generate key
    key = f"af_{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(key.encode()).hexdigest()
    key_prefix = key[:12]
    last_4_chars = key[-4:]
    
    # Calculate expiration
    expires_at = None
    if key_data.expires_in_days:
        expires_at = datetime.utcnow() + timedelta(days=key_data.expires_in_days)
    
    api_key = APIKey(
        name=key_data.name,
        user_id=current_user["user_id"],
        key_hash=key_hash,
        key_prefix=key_prefix,
        last_4_chars=last_4_chars,
        scopes=key_data.scopes or ["read", "write"],
        allowed_ips=key_data.allowed_ips or [],
        expires_at=expires_at,
        description=key_data.description,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    
    return {
        "id": api_key.id,
        "name": api_key.name,
        "key": key,  # Only time this is returned
        "scopes": api_key.scopes,
        "expires_at": api_key.expires_at,
        "created_at": api_key.created_at
    }


@router.get("/", response_model=List[APIKeyResponse])
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List API keys for current user"""
    result = await db.execute(
        select(APIKey).where(APIKey.user_id == current_user["user_id"])
    )
    keys = result.scalars().all()
    return keys


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    key_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete an API key"""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.user_id == current_user["user_id"]
        )
    )
    api_key = result.scalar_one_or_none()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    await db.delete(api_key)
    await db.commit()
    return None


async def verify_api_key(
    api_key: str = Header(..., alias="X-API-Key"),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Verify API key and return user info"""
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    result = await db.execute(
        select(APIKey).where(
            APIKey.key_hash == key_hash,
            APIKey.is_active == True
        )
    )
    api_key_obj = result.scalar_one_or_none()
    
    if not api_key_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    # Check expiration
    if api_key_obj.expires_at and api_key_obj.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key has expired"
        )
    
    # Check IP whitelist
    if api_key_obj.allowed_ips and request:
        client_ip = request.client.host if request.client else None
        if client_ip not in api_key_obj.allowed_ips:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="IP address not allowed"
            )
    
    # Update usage
    api_key_obj.last_used_at = datetime.utcnow()
    api_key_obj.usage_count += 1
    await db.commit()
    
    return {
        "user_id": api_key_obj.user_id,
        "organization_id": api_key_obj.organization_id,
        "scopes": api_key_obj.scopes
    }

