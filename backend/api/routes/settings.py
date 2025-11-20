"""
User and organization settings API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from core.database import get_db
from api.routes.auth import get_current_user

router = APIRouter()


class UserSettings(BaseModel):
    email_notifications: bool = True
    sms_notifications: bool = False
    theme: str = "light"
    timezone: str = "UTC"
    language: str = "en"


@router.get("/user")
async def get_user_settings(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get user settings"""
    # In production, this would fetch from UserSettings table
    return {
        "user_id": current_user["user_id"],
        "settings": {
            "email_notifications": True,
            "sms_notifications": False,
            "theme": "light",
            "timezone": "UTC",
            "language": "en"
        }
    }


@router.patch("/user")
async def update_user_settings(
    settings: UserSettings,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update user settings"""
    # In production, this would update UserSettings table
    return {
        "message": "Settings updated",
        "settings": settings.dict()
    }

