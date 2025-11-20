"""
Zoom integration
"""

import httpx
from typing import Dict, Any
import structlog
import base64

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class ZoomIntegration(BaseIntegration):
    """Zoom integration for video conferencing"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Zoom action"""
        if action == "create_meeting":
            return await self._create_meeting(params)
        elif action == "get_meeting":
            return await self._get_meeting(params)
        elif action == "update_meeting":
            return await self._update_meeting(params)
        elif action == "list_meetings":
            return await self._list_meetings(params)
        else:
            raise ValueError(f"Unknown Zoom action: {action}")
    
    def _get_access_token(self, params: Dict[str, Any]) -> str:
        """Get Zoom OAuth access token"""
        # In production, would use proper OAuth flow
        # For now, return provided token
        return params.get("access_token", "")
    
    async def _create_meeting(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Zoom meeting"""
        try:
            access_token = self._get_access_token(params)
            user_id = params.get("user_id", "me")
            topic = params.get("topic", "Meeting")
            start_time = params.get("start_time")
            duration = params.get("duration", 30)
            timezone = params.get("timezone", "UTC")
            
            meeting_data = {
                "topic": topic,
                "type": 2,  # Scheduled meeting
                "duration": duration,
                "timezone": timezone
            }
            
            if start_time:
                meeting_data["start_time"] = start_time
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.zoom.us/v2/users/{user_id}/meetings",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json=meeting_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "meeting_id": result.get("id"),
                "join_url": result.get("join_url"),
                "start_url": result.get("start_url"),
                "meeting": result
            }
        except Exception as e:
            logger.error("zoom_create_meeting_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_meeting(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Zoom meeting"""
        try:
            access_token = self._get_access_token(params)
            meeting_id = params.get("meeting_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.zoom.us/v2/meetings/{meeting_id}",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "meeting": result
            }
        except Exception as e:
            logger.error("zoom_get_meeting_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_meeting(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Zoom meeting"""
        try:
            access_token = self._get_access_token(params)
            meeting_id = params.get("meeting_id")
            updates = params.get("updates", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"https://api.zoom.us/v2/meetings/{meeting_id}",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json=updates,
                    timeout=30.0
                )
                response.raise_for_status()
            
            return {
                "success": True,
                "message": "Meeting updated"
            }
        except Exception as e:
            logger.error("zoom_update_meeting_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_meetings(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List Zoom meetings"""
        try:
            access_token = self._get_access_token(params)
            user_id = params.get("user_id", "me")
            limit = params.get("limit", 30)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.zoom.us/v2/users/{user_id}/meetings",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    params={"page_size": min(limit, 300)},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "meetings": result.get("meetings", []),
                "total": result.get("total_records", 0)
            }
        except Exception as e:
            logger.error("zoom_list_meetings_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Zoom actions"""
        return [
            {
                "id": "create_meeting",
                "name": "Create Meeting",
                "description": "Create a Zoom meeting",
                "params": {
                    "access_token": "string (Zoom OAuth token)",
                    "user_id": "string (default: 'me')",
                    "topic": "string",
                    "start_time": "string (optional, ISO format)",
                    "duration": "number (optional, minutes)",
                    "timezone": "string (optional)"
                }
            },
            {
                "id": "get_meeting",
                "name": "Get Meeting",
                "description": "Get meeting details",
                "params": {
                    "access_token": "string",
                    "meeting_id": "string"
                }
            },
            {
                "id": "update_meeting",
                "name": "Update Meeting",
                "description": "Update a meeting",
                "params": {
                    "access_token": "string",
                    "meeting_id": "string",
                    "updates": "object"
                }
            },
            {
                "id": "list_meetings",
                "name": "List Meetings",
                "description": "List user's meetings",
                "params": {
                    "access_token": "string",
                    "user_id": "string (optional)",
                    "limit": "number (optional)"
                }
            }
        ]

