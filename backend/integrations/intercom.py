"""
Intercom integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class IntercomIntegration(BaseIntegration):
    """Intercom integration for customer messaging"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Intercom action"""
        if action == "create_contact":
            return await self._create_contact(params)
        elif action == "send_message":
            return await self._send_message(params)
        elif action == "create_conversation":
            return await self._create_conversation(params)
        elif action == "search_contacts":
            return await self._search_contacts(params)
        else:
            raise ValueError(f"Unknown Intercom action: {action}")
    
    async def _create_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create an Intercom contact"""
        try:
            access_token = params.get("access_token")
            email = params.get("email")
            name = params.get("name", "")
            custom_attributes = params.get("custom_attributes", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.intercom.io/contacts",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Intercom-Version": "2.10"
                    },
                    json={
                        "email": email,
                        "name": name,
                        "custom_attributes": custom_attributes
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "contact_id": result.get("id"),
                "contact": result
            }
        except Exception as e:
            logger.error("intercom_create_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_message(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message via Intercom"""
        try:
            access_token = params.get("access_token")
            from_id = params.get("from_id")  # Admin ID
            to_id = params.get("to_id")  # Contact ID
            message_body = params.get("message", "")
            message_type = params.get("message_type", "comment")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.intercom.io/messages",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Intercom-Version": "2.10"
                    },
                    json={
                        "message_type": message_type,
                        "subject": params.get("subject"),
                        "body": message_body,
                        "from": {
                            "type": "admin",
                            "id": from_id
                        },
                        "to": {
                            "type": "contact",
                            "id": to_id
                        }
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "message_id": result.get("id"),
                "message": result
            }
        except Exception as e:
            logger.error("intercom_send_message_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_conversation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a conversation"""
        try:
            access_token = params.get("access_token")
            contact_id = params.get("contact_id")
            message = params.get("message", "")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.intercom.io/conversations",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Intercom-Version": "2.10"
                    },
                    json={
                        "from": {
                            "type": "contact",
                            "id": contact_id
                        },
                        "body": message
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "conversation_id": result.get("id"),
                "conversation": result
            }
        except Exception as e:
            logger.error("intercom_create_conversation_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search_contacts(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search Intercom contacts"""
        try:
            access_token = params.get("access_token")
            query = params.get("query", "")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.intercom.io/contacts/search",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Intercom-Version": "2.10"
                    },
                    json={
                        "query": {
                            "operator": "OR",
                            "value": [
                                {"field": "email", "operator": "=", "value": query}
                            ]
                        }
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "contacts": result.get("data", []),
                "total": result.get("total_count", 0)
            }
        except Exception as e:
            logger.error("intercom_search_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Intercom actions"""
        return [
            {
                "id": "create_contact",
                "name": "Create Contact",
                "description": "Create a new Intercom contact",
                "params": {
                    "access_token": "string (Intercom access token)",
                    "email": "string",
                    "name": "string (optional)",
                    "custom_attributes": "object (optional)"
                }
            },
            {
                "id": "send_message",
                "name": "Send Message",
                "description": "Send a message to a contact",
                "params": {
                    "access_token": "string",
                    "from_id": "string (admin ID)",
                    "to_id": "string (contact ID)",
                    "message": "string",
                    "message_type": "string (comment, email, optional)",
                    "subject": "string (optional)"
                }
            },
            {
                "id": "create_conversation",
                "name": "Create Conversation",
                "description": "Create a new conversation",
                "params": {
                    "access_token": "string",
                    "contact_id": "string",
                    "message": "string"
                }
            },
            {
                "id": "search_contacts",
                "name": "Search Contacts",
                "description": "Search for contacts",
                "params": {
                    "access_token": "string",
                    "query": "string"
                }
            }
        ]

