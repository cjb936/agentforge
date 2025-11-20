"""
Trello integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class TrelloIntegration(BaseIntegration):
    """Trello integration for project management"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Trello action"""
        if action == "create_card":
            return await self._create_card(params)
        elif action == "get_card":
            return await self._get_card(params)
        elif action == "update_card":
            return await self._update_card(params)
        elif action == "add_comment":
            return await self._add_comment(params)
        else:
            raise ValueError(f"Unknown Trello action: {action}")
    
    async def _create_card(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Trello card"""
        try:
            api_key = params.get("api_key")
            token = params.get("token")
            list_id = params.get("list_id")
            name = params.get("name", "")
            desc = params.get("description", "")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.trello.com/1/cards",
                    params={
                        "key": api_key,
                        "token": token,
                        "idList": list_id,
                        "name": name,
                        "desc": desc
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "card_id": result.get("id"),
                "card": result
            }
        except Exception as e:
            logger.error("trello_create_card_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_card(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Trello card"""
        try:
            api_key = params.get("api_key")
            token = params.get("token")
            card_id = params.get("card_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.trello.com/1/cards/{card_id}",
                    params={
                        "key": api_key,
                        "token": token
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "card": result
            }
        except Exception as e:
            logger.error("trello_get_card_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_card(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Trello card"""
        try:
            api_key = params.get("api_key")
            token = params.get("token")
            card_id = params.get("card_id")
            updates = params.get("updates", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://api.trello.com/1/cards/{card_id}",
                    params={
                        "key": api_key,
                        "token": token,
                        **updates
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "card": result
            }
        except Exception as e:
            logger.error("trello_update_card_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _add_comment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add a comment to a Trello card"""
        try:
            api_key = params.get("api_key")
            token = params.get("token")
            card_id = params.get("card_id")
            text = params.get("text", "")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.trello.com/1/cards/{card_id}/actions/comments",
                    params={
                        "key": api_key,
                        "token": token,
                        "text": text
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "comment": result
            }
        except Exception as e:
            logger.error("trello_add_comment_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Trello actions"""
        return [
            {
                "id": "create_card",
                "name": "Create Card",
                "description": "Create a new Trello card",
                "params": {
                    "api_key": "string (Trello API key)",
                    "token": "string (Trello token)",
                    "list_id": "string",
                    "name": "string",
                    "description": "string (optional)"
                }
            },
            {
                "id": "get_card",
                "name": "Get Card",
                "description": "Get a Trello card by ID",
                "params": {
                    "api_key": "string",
                    "token": "string",
                    "card_id": "string"
                }
            },
            {
                "id": "update_card",
                "name": "Update Card",
                "description": "Update a Trello card",
                "params": {
                    "api_key": "string",
                    "token": "string",
                    "card_id": "string",
                    "updates": "object"
                }
            },
            {
                "id": "add_comment",
                "name": "Add Comment",
                "description": "Add a comment to a card",
                "params": {
                    "api_key": "string",
                    "token": "string",
                    "card_id": "string",
                    "text": "string"
                }
            }
        ]

