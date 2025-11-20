"""
HubSpot integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class HubSpotIntegration(BaseIntegration):
    """HubSpot integration for CRM and marketing"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute HubSpot action"""
        if action == "create_contact":
            return await self._create_contact(params)
        elif action == "get_contact":
            return await self._get_contact(params)
        elif action == "update_contact":
            return await self._update_contact(params)
        elif action == "create_deal":
            return await self._create_deal(params)
        elif action == "search_contacts":
            return await self._search_contacts(params)
        else:
            raise ValueError(f"Unknown HubSpot action: {action}")
    
    async def _create_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a HubSpot contact"""
        try:
            api_key = params.get("api_key")
            properties = params.get("properties", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.hubapi.com/crm/v3/objects/contacts",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"properties": properties},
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
            logger.error("hubspot_create_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a HubSpot contact"""
        try:
            api_key = params.get("api_key")
            contact_id = params.get("contact_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.hubapi.com/crm/v3/objects/contacts/{contact_id}",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "contact": result
            }
        except Exception as e:
            logger.error("hubspot_get_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a HubSpot contact"""
        try:
            api_key = params.get("api_key")
            contact_id = params.get("contact_id")
            properties = params.get("properties", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"https://api.hubapi.com/crm/v3/objects/contacts/{contact_id}",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"properties": properties},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "contact": result
            }
        except Exception as e:
            logger.error("hubspot_update_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_deal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a HubSpot deal"""
        try:
            api_key = params.get("api_key")
            properties = params.get("properties", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.hubapi.com/crm/v3/objects/deals",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"properties": properties},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "deal_id": result.get("id"),
                "deal": result
            }
        except Exception as e:
            logger.error("hubspot_create_deal_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search_contacts(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search HubSpot contacts"""
        try:
            api_key = params.get("api_key")
            search_query = params.get("query", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.hubapi.com/crm/v3/objects/contacts/search",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json=search_query,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "results": result.get("results", []),
                "total": result.get("total", 0)
            }
        except Exception as e:
            logger.error("hubspot_search_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available HubSpot actions"""
        return [
            {
                "id": "create_contact",
                "name": "Create Contact",
                "description": "Create a new HubSpot contact",
                "params": {
                    "api_key": "string (HubSpot API key)",
                    "properties": "object (contact properties)"
                }
            },
            {
                "id": "get_contact",
                "name": "Get Contact",
                "description": "Get a HubSpot contact by ID",
                "params": {
                    "api_key": "string",
                    "contact_id": "string"
                }
            },
            {
                "id": "update_contact",
                "name": "Update Contact",
                "description": "Update a HubSpot contact",
                "params": {
                    "api_key": "string",
                    "contact_id": "string",
                    "properties": "object"
                }
            },
            {
                "id": "create_deal",
                "name": "Create Deal",
                "description": "Create a new HubSpot deal",
                "params": {
                    "api_key": "string",
                    "properties": "object (deal properties)"
                }
            },
            {
                "id": "search_contacts",
                "name": "Search Contacts",
                "description": "Search HubSpot contacts",
                "params": {
                    "api_key": "string",
                    "query": "object (search query)"
                }
            }
        ]

