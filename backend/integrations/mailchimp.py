"""
Mailchimp integration
"""

import httpx
from typing import Dict, Any, List
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class MailchimpIntegration(BaseIntegration):
    """Mailchimp integration for email marketing"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Mailchimp action"""
        if action == "add_subscriber":
            return await self._add_subscriber(params)
        elif action == "create_campaign":
            return await self._create_campaign(params)
        elif action == "get_list_members":
            return await self._get_list_members(params)
        elif action == "update_subscriber":
            return await self._update_subscriber(params)
        else:
            raise ValueError(f"Unknown Mailchimp action: {action}")
    
    async def _add_subscriber(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add a subscriber to a Mailchimp list"""
        try:
            api_key = params.get("api_key")
            list_id = params.get("list_id")
            email = params.get("email")
            status = params.get("status", "subscribed")  # subscribed, unsubscribed, cleaned, pending
            merge_fields = params.get("merge_fields", {})
            
            # Extract datacenter from API key
            datacenter = api_key.split("-")[-1]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{datacenter}.api.mailchimp.com/3.0/lists/{list_id}/members",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "email_address": email,
                        "status": status,
                        "merge_fields": merge_fields
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "subscriber_id": result.get("id"),
                "subscriber": result
            }
        except Exception as e:
            logger.error("mailchimp_add_subscriber_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_campaign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Mailchimp campaign"""
        try:
            api_key = params.get("api_key")
            list_id = params.get("list_id")
            subject = params.get("subject", "")
            from_name = params.get("from_name", "")
            from_email = params.get("from_email", "")
            html_content = params.get("html_content", "")
            
            datacenter = api_key.split("-")[-1]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{datacenter}.api.mailchimp.com/3.0/campaigns",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "type": "regular",
                        "recipients": {
                            "list_id": list_id
                        },
                        "settings": {
                            "subject_line": subject,
                            "from_name": from_name,
                            "reply_to": from_email
                        },
                        "content_type": "html",
                        "html": html_content
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "campaign_id": result.get("id"),
                "campaign": result
            }
        except Exception as e:
            logger.error("mailchimp_create_campaign_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_list_members(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get members from a Mailchimp list"""
        try:
            api_key = params.get("api_key")
            list_id = params.get("list_id")
            count = params.get("count", 10)
            
            datacenter = api_key.split("-")[-1]
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{datacenter}.api.mailchimp.com/3.0/lists/{list_id}/members",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    params={"count": min(count, 1000)},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "members": result.get("members", []),
                "total": result.get("total_items", 0)
            }
        except Exception as e:
            logger.error("mailchimp_get_members_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_subscriber(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Mailchimp subscriber"""
        try:
            api_key = params.get("api_key")
            list_id = params.get("list_id")
            subscriber_hash = params.get("subscriber_hash")  # MD5 hash of email
            updates = params.get("updates", {})
            
            datacenter = api_key.split("-")[-1]
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"https://{datacenter}.api.mailchimp.com/3.0/lists/{list_id}/members/{subscriber_hash}",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json=updates,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "subscriber": result
            }
        except Exception as e:
            logger.error("mailchimp_update_subscriber_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Mailchimp actions"""
        return [
            {
                "id": "add_subscriber",
                "name": "Add Subscriber",
                "description": "Add a subscriber to a list",
                "params": {
                    "api_key": "string (Mailchimp API key)",
                    "list_id": "string",
                    "email": "string",
                    "status": "string (subscribed, unsubscribed, pending)",
                    "merge_fields": "object (optional)"
                }
            },
            {
                "id": "create_campaign",
                "name": "Create Campaign",
                "description": "Create an email campaign",
                "params": {
                    "api_key": "string",
                    "list_id": "string",
                    "subject": "string",
                    "from_name": "string",
                    "from_email": "string",
                    "html_content": "string"
                }
            },
            {
                "id": "get_list_members",
                "name": "Get List Members",
                "description": "Get members from a list",
                "params": {
                    "api_key": "string",
                    "list_id": "string",
                    "count": "number (optional)"
                }
            },
            {
                "id": "update_subscriber",
                "name": "Update Subscriber",
                "description": "Update subscriber information",
                "params": {
                    "api_key": "string",
                    "list_id": "string",
                    "subscriber_hash": "string (MD5 of email)",
                    "updates": "object"
                }
            }
        ]

