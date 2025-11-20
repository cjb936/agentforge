"""
Discord integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class DiscordIntegration(BaseIntegration):
    """Discord integration for messaging and bot interactions"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Discord action"""
        if action == "send_message":
            return await self._send_message(params)
        elif action == "send_dm":
            return await self._send_dm(params)
        elif action == "create_channel":
            return await self._create_channel(params)
        elif action == "get_user":
            return await self._get_user(params)
        else:
            raise ValueError(f"Unknown Discord action: {action}")
    
    async def _send_message(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message to a Discord channel"""
        try:
            bot_token = params.get("bot_token")
            channel_id = params.get("channel_id")
            content = params.get("content", "")
            embed = params.get("embed")
            
            payload = {"content": content}
            if embed:
                payload["embeds"] = [embed]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://discord.com/api/v10/channels/{channel_id}/messages",
                    headers={
                        "Authorization": f"Bot {bot_token}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=10.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("discord_message_sent", message_id=result.get("id"))
            
            return {
                "success": True,
                "message_id": result.get("id"),
                "message": result
            }
        except Exception as e:
            logger.error("discord_send_message_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_dm(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a direct message to a user"""
        try:
            bot_token = params.get("bot_token")
            user_id = params.get("user_id")
            content = params.get("content", "")
            
            # Create DM channel
            async with httpx.AsyncClient() as client:
                # Create DM
                dm_response = await client.post(
                    "https://discord.com/api/v10/users/@me/channels",
                    headers={
                        "Authorization": f"Bot {bot_token}",
                        "Content-Type": "application/json"
                    },
                    json={"recipient_id": user_id},
                    timeout=10.0
                )
                dm_response.raise_for_status()
                dm_channel = dm_response.json()
                channel_id = dm_channel["id"]
                
                # Send message
                msg_response = await client.post(
                    f"https://discord.com/api/v10/channels/{channel_id}/messages",
                    headers={
                        "Authorization": f"Bot {bot_token}",
                        "Content-Type": "application/json"
                    },
                    json={"content": content},
                    timeout=10.0
                )
                msg_response.raise_for_status()
                result = msg_response.json()
            
            return {
                "success": True,
                "message_id": result.get("id"),
                "channel_id": channel_id
            }
        except Exception as e:
            logger.error("discord_send_dm_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_channel(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Discord channel"""
        try:
            bot_token = params.get("bot_token")
            guild_id = params.get("guild_id")
            name = params.get("name")
            channel_type = params.get("type", 0)  # 0 = text, 2 = voice
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://discord.com/api/v10/guilds/{guild_id}/channels",
                    headers={
                        "Authorization": f"Bot {bot_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "name": name,
                        "type": channel_type
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "channel_id": result.get("id"),
                "channel": result
            }
        except Exception as e:
            logger.error("discord_create_channel_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_user(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get Discord user information"""
        try:
            bot_token = params.get("bot_token")
            user_id = params.get("user_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://discord.com/api/v10/users/{user_id}",
                    headers={
                        "Authorization": f"Bot {bot_token}"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "user": result
            }
        except Exception as e:
            logger.error("discord_get_user_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Discord actions"""
        return [
            {
                "id": "send_message",
                "name": "Send Message",
                "description": "Send a message to a Discord channel",
                "params": {
                    "bot_token": "string (Discord bot token)",
                    "channel_id": "string",
                    "content": "string (message content)",
                    "embed": "object (optional)"
                }
            },
            {
                "id": "send_dm",
                "name": "Send Direct Message",
                "description": "Send a direct message to a user",
                "params": {
                    "bot_token": "string",
                    "user_id": "string",
                    "content": "string"
                }
            },
            {
                "id": "create_channel",
                "name": "Create Channel",
                "description": "Create a new Discord channel",
                "params": {
                    "bot_token": "string",
                    "guild_id": "string",
                    "name": "string",
                    "type": "number (0=text, 2=voice)"
                }
            },
            {
                "id": "get_user",
                "name": "Get User",
                "description": "Get Discord user information",
                "params": {
                    "bot_token": "string",
                    "user_id": "string"
                }
            }
        ]

