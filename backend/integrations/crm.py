"""
CRM integration (generic, works with Salesforce, HubSpot, etc.)
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class CRMIntegration(BaseIntegration):
    """Generic CRM integration for Salesforce, HubSpot, etc."""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute CRM action"""
        if action == "create_contact":
            return await self._create_contact(params)
        elif action == "update_contact":
            return await self._update_contact(params)
        elif action == "get_contact":
            return await self._get_contact(params)
        elif action == "create_deal":
            return await self._create_deal(params)
        elif action == "search":
            return await self._search(params)
        else:
            raise ValueError(f"Unknown CRM action: {action}")
    
    async def _create_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a contact in CRM"""
        try:
            base_url = params.get("base_url")
            api_key = params.get("api_key")
            contact_data = params.get("contact_data", {})
            crm_type = params.get("crm_type", "hubspot")  # hubspot, salesforce, etc.
            
            if crm_type == "hubspot":
                url = f"{base_url}/crm/v3/objects/contacts"
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            elif crm_type == "salesforce":
                url = f"{base_url}/services/data/v57.0/sobjects/Contact"
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            else:
                # Generic REST API
                url = f"{base_url}/contacts"
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=contact_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("crm_contact_created", crm_type=crm_type)
            
            return {
                "success": True,
                "contact_id": result.get("id") or result.get("objectId"),
                "data": result
            }
        except Exception as e:
            logger.error("crm_create_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a contact in CRM"""
        try:
            base_url = params.get("base_url")
            api_key = params.get("api_key")
            contact_id = params.get("contact_id")
            contact_data = params.get("contact_data", {})
            crm_type = params.get("crm_type", "hubspot")
            
            if crm_type == "hubspot":
                url = f"{base_url}/crm/v3/objects/contacts/{contact_id}"
            elif crm_type == "salesforce":
                url = f"{base_url}/services/data/v57.0/sobjects/Contact/{contact_id}"
            else:
                url = f"{base_url}/contacts/{contact_id}"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    url,
                    headers=headers,
                    json=contact_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "data": result
            }
        except Exception as e:
            logger.error("crm_update_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_contact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a contact from CRM"""
        try:
            base_url = params.get("base_url")
            api_key = params.get("api_key")
            contact_id = params.get("contact_id")
            crm_type = params.get("crm_type", "hubspot")
            
            if crm_type == "hubspot":
                url = f"{base_url}/crm/v3/objects/contacts/{contact_id}"
            elif crm_type == "salesforce":
                url = f"{base_url}/services/data/v57.0/sobjects/Contact/{contact_id}"
            else:
                url = f"{base_url}/contacts/{contact_id}"
            
            headers = {
                "Authorization": f"Bearer {api_key}"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "contact": result
            }
        except Exception as e:
            logger.error("crm_get_contact_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_deal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a deal/opportunity in CRM"""
        try:
            base_url = params.get("base_url")
            api_key = params.get("api_key")
            deal_data = params.get("deal_data", {})
            crm_type = params.get("crm_type", "hubspot")
            
            if crm_type == "hubspot":
                url = f"{base_url}/crm/v3/objects/deals"
            elif crm_type == "salesforce":
                url = f"{base_url}/services/data/v57.0/sobjects/Opportunity"
            else:
                url = f"{base_url}/deals"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=deal_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "deal_id": result.get("id") or result.get("objectId"),
                "data": result
            }
        except Exception as e:
            logger.error("crm_create_deal_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search CRM records"""
        try:
            base_url = params.get("base_url")
            api_key = params.get("api_key")
            query = params.get("query", {})
            crm_type = params.get("crm_type", "hubspot")
            
            if crm_type == "hubspot":
                url = f"{base_url}/crm/v3/objects/contacts/search"
            elif crm_type == "salesforce":
                url = f"{base_url}/services/data/v57.0/query"
            else:
                url = f"{base_url}/search"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=query,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "results": result.get("results") or result.get("records", []),
                "total": result.get("total") or len(result.get("records", []))
            }
        except Exception as e:
            logger.error("crm_search_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available CRM actions"""
        return [
            {
                "id": "create_contact",
                "name": "Create Contact",
                "description": "Create a new contact in CRM",
                "params": {
                    "base_url": "string (CRM API base URL)",
                    "api_key": "string (API key or token)",
                    "crm_type": "string (hubspot, salesforce, or generic)",
                    "contact_data": "object (contact information)"
                }
            },
            {
                "id": "update_contact",
                "name": "Update Contact",
                "description": "Update an existing contact",
                "params": {
                    "base_url": "string",
                    "api_key": "string",
                    "contact_id": "string",
                    "crm_type": "string",
                    "contact_data": "object"
                }
            },
            {
                "id": "get_contact",
                "name": "Get Contact",
                "description": "Retrieve a contact by ID",
                "params": {
                    "base_url": "string",
                    "api_key": "string",
                    "contact_id": "string",
                    "crm_type": "string"
                }
            },
            {
                "id": "create_deal",
                "name": "Create Deal",
                "description": "Create a new deal/opportunity",
                "params": {
                    "base_url": "string",
                    "api_key": "string",
                    "crm_type": "string",
                    "deal_data": "object"
                }
            },
            {
                "id": "search",
                "name": "Search",
                "description": "Search CRM records",
                "params": {
                    "base_url": "string",
                    "api_key": "string",
                    "crm_type": "string",
                    "query": "object (search query)"
                }
            }
        ]

