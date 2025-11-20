"""
Real-time features API routes
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from core.websocket import manager, websocket_endpoint
from api.routes.auth import get_current_user
from datetime import datetime
import structlog

router = APIRouter()
logger = structlog.get_logger()


@router.websocket("/ws/{channel}")
async def websocket_route(websocket: WebSocket, channel: str):
    """WebSocket endpoint for real-time updates"""
    await websocket_endpoint(websocket, channel)


@router.post("/notify/{channel}")
async def send_notification(
    channel: str,
    message: dict,
    current_user: dict = Depends(get_current_user)
):
    """Send a notification to a channel"""
    await manager.broadcast({
        "type": "notification",
        "channel": channel,
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }, channel)
    
    return {"success": True, "message": "Notification sent"}


@router.post("/notify/user/{user_id}")
async def send_user_notification(
    user_id: str,
    message: dict,
    current_user: dict = Depends(get_current_user)
):
    """Send a notification to a specific user"""
    await manager.send_to_user({
        "type": "notification",
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }, user_id)
    
    return {"success": True, "message": "Notification sent"}

