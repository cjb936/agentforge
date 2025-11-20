"""
Salesforce integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class SalesforceIntegration(BaseIntegration):
    """Salesforce integration for CRM operations"""
    
    def __init__(self):
        self.access_token = None
        self.instance_url = None
    
    async def _authenticate(self, params: Dict[str, Any]) -> bool:
        """Authenticate with Salesforce"""
        try:
            client_id = params.get("client_id")
            client_secret = params.get("client_secret")
            username = params.get("username")
            password = params.get("password")
            security_token = params.get("security_token")
            sandbox = params.get("sandbox", False)
            
            login_url = "https://test.salesforce.com" if sandbox else "https://login.salesforce.com"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{login_url}/services/oauth2/token",
                    data={
                        "grant_type": "password",
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "username": username,
                        "password": password + security_token
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                self.access_token = result.get("access_token")
                self.instance_url = result.get("instance_url")
                
                return True
        except Exception as e:
            logger.error("salesforce_auth_failed", error=str(e))
            return False
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Salesforce action"""
        # Authenticate if needed
        if not self.access_token:
            if not await self._authenticate(params):
                return {"success": False, "error": "Authentication failed"}
        
        if action == "query":
            return await self._query(params)
        elif action == "create_record":
            return await self._create_record(params)
        elif action == "update_record":
            return await self._update_record(params)
        elif action == "get_record":
            return await self._get_record(params)
        else:
            raise ValueError(f"Unknown Salesforce action: {action}")
    
    async def _query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute SOQL query"""
        try:
            soql = params.get("soql")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.instance_url}/services/data/v57.0/query",
                    headers={
                        "Authorization": f"Bearer {self.access_token}"
                    },
                    params={"q": soql},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "records": result.get("records", []),
                "total_size": result.get("totalSize", 0)
            }
        except Exception as e:
            logger.error("salesforce_query_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Salesforce record"""
        try:
            sobject_type = params.get("sobject_type")  # Account, Contact, etc.
            fields = params.get("fields", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.instance_url}/services/data/v57.0/sobjects/{sobject_type}",
                    headers={
                        "Authorization": f"Bearer {self.access_token}",
                        "Content-Type": "application/json"
                    },
                    json=fields,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "id": result.get("id"),
                "result": result
            }
        except Exception as e:
            logger.error("salesforce_create_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Salesforce record"""
        try:
            sobject_type = params.get("sobject_type")
            record_id = params.get("record_id")
            fields = params.get("fields", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"{self.instance_url}/services/data/v57.0/sobjects/{sobject_type}/{record_id}",
                    headers={
                        "Authorization": f"Bearer {self.access_token}",
                        "Content-Type": "application/json"
                    },
                    json=fields,
                    timeout=30.0
                )
                response.raise_for_status()
            
            return {
                "success": True,
                "message": "Record updated"
            }
        except Exception as e:
            logger.error("salesforce_update_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Salesforce record"""
        try:
            sobject_type = params.get("sobject_type")
            record_id = params.get("record_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.instance_url}/services/data/v57.0/sobjects/{sobject_type}/{record_id}",
                    headers={
                        "Authorization": f"Bearer {self.access_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "record": result
            }
        except Exception as e:
            logger.error("salesforce_get_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Salesforce actions"""
        return [
            {
                "id": "query",
                "name": "SOQL Query",
                "description": "Execute a SOQL query",
                "params": {
                    "client_id": "string",
                    "client_secret": "string",
                    "username": "string",
                    "password": "string",
                    "security_token": "string",
                    "sandbox": "boolean (optional)",
                    "soql": "string (SOQL query)"
                }
            },
            {
                "id": "create_record",
                "name": "Create Record",
                "description": "Create a Salesforce record",
                "params": {
                    "sobject_type": "string (Account, Contact, etc.)",
                    "fields": "object"
                }
            },
            {
                "id": "update_record",
                "name": "Update Record",
                "description": "Update a Salesforce record",
                "params": {
                    "sobject_type": "string",
                    "record_id": "string",
                    "fields": "object"
                }
            },
            {
                "id": "get_record",
                "name": "Get Record",
                "description": "Get a Salesforce record by ID",
                "params": {
                    "sobject_type": "string",
                    "record_id": "string"
                }
            }
        ]

