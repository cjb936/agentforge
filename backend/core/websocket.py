"""
WebSocket support for real-time features
"""

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Set
import json
import structlog
from datetime import datetime

logger = structlog.get_logger()


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, channel: str):
        """Connect a WebSocket to a channel"""
        await websocket.accept()
        
        if channel not in self.active_connections:
            self.active_connections[channel] = set()
        
        self.active_connections[channel].add(websocket)
        logger.info("websocket_connected", channel=channel, total=len(self.active_connections[channel]))
    
    def disconnect(self, websocket: WebSocket, channel: str):
        """Disconnect a WebSocket from a channel"""
        if channel in self.active_connections:
            self.active_connections[channel].discard(websocket)
            if not self.active_connections[channel]:
                del self.active_connections[channel]
        logger.info("websocket_disconnected", channel=channel)
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to a specific WebSocket"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error("websocket_send_failed", error=str(e))
    
    async def broadcast(self, message: dict, channel: str):
        """Broadcast message to all connections in a channel"""
        if channel not in self.active_connections:
            return
        
        disconnected = set()
        for connection in self.active_connections[channel]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning("websocket_broadcast_failed", error=str(e))
                disconnected.add(connection)
        
        # Remove disconnected connections
        for connection in disconnected:
            self.active_connections[channel].discard(connection)
    
    async def send_to_user(self, message: dict, user_id: str):
        """Send message to all connections for a specific user"""
        user_channel = f"user_{user_id}"
        await self.broadcast(message, user_channel)


# Global connection manager
manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, channel: str):
    """WebSocket endpoint handler"""
    await manager.connect(websocket, channel)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                # Handle incoming messages
                if message.get("type") == "ping":
                    await manager.send_personal_message({"type": "pong"}, websocket)
                elif message.get("type") == "subscribe":
                    # Subscribe to additional channels
                    new_channel = message.get("channel")
                    if new_channel:
                        await manager.connect(websocket, new_channel)
            except json.JSONDecodeError:
                logger.warning("invalid_websocket_message", data=data)
    except WebSocketDisconnect:
        manager.disconnect(websocket, channel)

