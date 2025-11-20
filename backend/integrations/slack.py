"""
Slack integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class SlackIntegration(BaseIntegration):
    """Slack integration for sending messages and interacting with Slack"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Slack action"""
        if action == "send_message":
            return await self._send_message(params)
        elif action == "send_dm":
            return await self._send_dm(params)
        elif action == "create_channel":
            return await self._create_channel(params)
        elif action == "list_channels":
            return await self._list_channels(params)
        else:
            raise ValueError(f"Unknown Slack action: {action}")
    
    async def _send_message(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message to a Slack channel"""
        try:
            webhook_url = params.get("webhook_url")
            channel = params.get("channel", "#general")
            text = params.get("text", "")
            blocks = params.get("blocks")
            
            payload = {
                "channel": channel,
                "text": text,
            }
            
            if blocks:
                payload["blocks"] = blocks
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook_url,
                    json=payload,
                    timeout=10.0
                )
                response.raise_for_status()
            
            logger.info("slack_message_sent", channel=channel)
            
            return {
                "success": True,
                "message": "Message sent successfully"
            }
        except Exception as e:
            logger.error("slack_send_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_dm(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a direct message to a user"""
        try:
            token = params.get("bot_token")
            user_id = params.get("user_id")
            text = params.get("text", "")
            
            # Open DM conversation
            async with httpx.AsyncClient() as client:
                # Open conversation
                conv_response = await client.post(
                    "https://slack.com/api/conversations.open",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"users": user_id},
                    timeout=10.0
                )
                conv_data = conv_response.json()
                
                if not conv_data.get("ok"):
                    raise ValueError(conv_data.get("error", "Failed to open conversation"))
                
                channel_id = conv_data["channel"]["id"]
                
                # Send message
                msg_response = await client.post(
                    "https://slack.com/api/chat.postMessage",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "channel": channel_id,
                        "text": text
                    },
                    timeout=10.0
                )
                msg_data = msg_response.json()
                
                if not msg_data.get("ok"):
                    raise ValueError(msg_data.get("error", "Failed to send message"))
            
            return {
                "success": True,
                "message": "DM sent successfully"
            }
        except Exception as e:
            logger.error("slack_dm_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_channel(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Slack channel"""
        try:
            token = params.get("bot_token")
            name = params.get("name")
            is_private = params.get("is_private", False)
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://slack.com/api/conversations.create",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "name": name,
                        "is_private": is_private
                    },
                    timeout=10.0
                )
                data = response.json()
                
                if not data.get("ok"):
                    raise ValueError(data.get("error", "Failed to create channel"))
            
            return {
                "success": True,
                "channel_id": data["channel"]["id"],
                "channel_name": data["channel"]["name"]
            }
        except Exception as e:
            logger.error("slack_create_channel_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_channels(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List Slack channels"""
        try:
            token = params.get("bot_token")
            types = params.get("types", "public_channel,private_channel")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://slack.com/api/conversations.list",
                    headers={"Authorization": f"Bearer {token}"},
                    params={"types": types},
                    timeout=10.0
                )
                data = response.json()
                
                if not data.get("ok"):
                    raise ValueError(data.get("error", "Failed to list channels"))
            
            return {
                "success": True,
                "channels": data.get("channels", [])
            }
        except Exception as e:
            logger.error("slack_list_channels_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Slack actions"""
        return [
            {
                "id": "send_message",
                "name": "Send Message",
                "description": "Send a message to a Slack channel",
                "params": {
                    "webhook_url": "string (Slack webhook URL)",
                    "channel": "string (channel name, optional)",
                    "text": "string (message text)",
                    "blocks": "array (Slack blocks, optional)"
                }
            },
            {
                "id": "send_dm",
                "name": "Send Direct Message",
                "description": "Send a direct message to a user",
                "params": {
                    "bot_token": "string (Slack bot token)",
                    "user_id": "string (Slack user ID)",
                    "text": "string (message text)"
                }
            },
            {
                "id": "create_channel",
                "name": "Create Channel",
                "description": "Create a new Slack channel",
                "params": {
                    "bot_token": "string (Slack bot token)",
                    "name": "string (channel name)",
                    "is_private": "boolean (optional)"
                }
            },
            {
                "id": "list_channels",
                "name": "List Channels",
                "description": "List all Slack channels",
                "params": {
                    "bot_token": "string (Slack bot token)",
                    "types": "string (optional, comma-separated)"
                }
            }
        ]

