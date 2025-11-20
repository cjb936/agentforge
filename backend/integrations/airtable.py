"""
Airtable integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class AirtableIntegration(BaseIntegration):
    """Airtable integration for database operations"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Airtable action"""
        if action == "create_record":
            return await self._create_record(params)
        elif action == "get_record":
            return await self._get_record(params)
        elif action == "update_record":
            return await self._update_record(params)
        elif action == "list_records":
            return await self._list_records(params)
        elif action == "delete_record":
            return await self._delete_record(params)
        else:
            raise ValueError(f"Unknown Airtable action: {action}")
    
    async def _create_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a record in Airtable"""
        try:
            api_key = params.get("api_key")
            base_id = params.get("base_id")
            table_name = params.get("table_name")
            fields = params.get("fields", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.airtable.com/v0/{base_id}/{table_name}",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"fields": fields},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("airtable_record_created", record_id=result.get("id"))
            
            return {
                "success": True,
                "record_id": result.get("id"),
                "record": result
            }
        except Exception as e:
            logger.error("airtable_create_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a record by ID"""
        try:
            api_key = params.get("api_key")
            base_id = params.get("base_id")
            table_name = params.get("table_name")
            record_id = params.get("record_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.airtable.com/v0/{base_id}/{table_name}/{record_id}",
                    headers={
                        "Authorization": f"Bearer {api_key}"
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
            logger.error("airtable_get_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a record"""
        try:
            api_key = params.get("api_key")
            base_id = params.get("base_id")
            table_name = params.get("table_name")
            record_id = params.get("record_id")
            fields = params.get("fields", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"https://api.airtable.com/v0/{base_id}/{table_name}/{record_id}",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"fields": fields},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "record": result
            }
        except Exception as e:
            logger.error("airtable_update_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_records(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List records from a table"""
        try:
            api_key = params.get("api_key")
            base_id = params.get("base_id")
            table_name = params.get("table_name")
            max_records = params.get("max_records", 100)
            filter_by_formula = params.get("filter_by_formula")
            
            query_params = {"maxRecords": min(max_records, 100)}
            if filter_by_formula:
                query_params["filterByFormula"] = filter_by_formula
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.airtable.com/v0/{base_id}/{table_name}",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    params=query_params,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "records": result.get("records", []),
                "offset": result.get("offset")
            }
        except Exception as e:
            logger.error("airtable_list_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _delete_record(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Delete a record"""
        try:
            api_key = params.get("api_key")
            base_id = params.get("base_id")
            table_name = params.get("table_name")
            record_id = params.get("record_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"https://api.airtable.com/v0/{base_id}/{table_name}/{record_id}",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "deleted": result.get("deleted", False),
                "id": result.get("id")
            }
        except Exception as e:
            logger.error("airtable_delete_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Airtable actions"""
        return [
            {
                "id": "create_record",
                "name": "Create Record",
                "description": "Create a new record in Airtable",
                "params": {
                    "api_key": "string (Airtable API key)",
                    "base_id": "string",
                    "table_name": "string",
                    "fields": "object (field values)"
                }
            },
            {
                "id": "get_record",
                "name": "Get Record",
                "description": "Get a record by ID",
                "params": {
                    "api_key": "string",
                    "base_id": "string",
                    "table_name": "string",
                    "record_id": "string"
                }
            },
            {
                "id": "update_record",
                "name": "Update Record",
                "description": "Update an existing record",
                "params": {
                    "api_key": "string",
                    "base_id": "string",
                    "table_name": "string",
                    "record_id": "string",
                    "fields": "object"
                }
            },
            {
                "id": "list_records",
                "name": "List Records",
                "description": "List records from a table",
                "params": {
                    "api_key": "string",
                    "base_id": "string",
                    "table_name": "string",
                    "max_records": "number (optional)",
                    "filter_by_formula": "string (optional)"
                }
            },
            {
                "id": "delete_record",
                "name": "Delete Record",
                "description": "Delete a record",
                "params": {
                    "api_key": "string",
                    "base_id": "string",
                    "table_name": "string",
                    "record_id": "string"
                }
            }
        ]

