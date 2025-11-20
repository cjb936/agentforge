"""
Notification management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.notification import Notification, NotificationPreference
from api.routes.auth import get_current_user
from sqlalchemy import select, update

router = APIRouter()


class NotificationCreate(BaseModel):
    type: str
    title: str
    message: str
    data: dict = {}
    channels: List[str] = ["in_app"]
    action_url: Optional[str] = None
    action_label: Optional[str] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_notification(
    notification_data: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a notification"""
    notification = Notification(
        user_id=current_user["user_id"],
        type=notification_data.type,
        title=notification_data.title,
        message=notification_data.message,
        data=notification_data.data,
        channels=notification_data.channels,
        action_url=notification_data.action_url,
        action_label=notification_data.action_label,
    )
    
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    
    # Send via WebSocket if in_app channel
    if "in_app" in notification_data.channels:
        from core.websocket import manager
        await manager.send_to_user({
            "type": "notification",
            "notification_id": notification.id,
            "title": notification.title,
            "message": notification.message,
            "timestamp": notification.created_at.isoformat()
        }, current_user["user_id"])
    
    return notification


@router.get("/", response_model=List[dict])
async def list_notifications(
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List notifications for current user"""
    query = select(Notification).where(
        Notification.user_id == current_user["user_id"]
    )
    
    if unread_only:
        query = query.where(Notification.is_read == False)
    
    query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    notifications = result.scalars().all()
    
    return [
        {
            "id": n.id,
            "type": n.type,
            "title": n.title,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
            "action_url": n.action_url,
            "action_label": n.action_label
        }
        for n in notifications
    ]


@router.patch("/{notification_id}/read")
async def mark_as_read(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Mark a notification as read"""
    result = await db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user["user_id"]
        )
    )
    notification = result.scalar_one_or_none()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    notification.is_read = True
    notification.read_at = datetime.utcnow()
    await db.commit()
    
    return {"success": True}


@router.post("/mark-all-read")
async def mark_all_as_read(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Mark all notifications as read"""
    await db.execute(
        update(Notification)
        .where(
            Notification.user_id == current_user["user_id"],
            Notification.is_read == False
        )
        .values(is_read=True, read_at=datetime.utcnow())
    )
    await db.commit()
    
    return {"success": True, "message": "All notifications marked as read"}


@router.get("/unread-count")
async def get_unread_count(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get count of unread notifications"""
    from sqlalchemy import func
    
    result = await db.execute(
        select(func.count(Notification.id)).where(
            Notification.user_id == current_user["user_id"],
            Notification.is_read == False
        )
    )
    count = result.scalar() or 0
    
    return {"unread_count": count}

