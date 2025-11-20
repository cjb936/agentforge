"""
Notion integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class NotionIntegration(BaseIntegration):
    """Notion integration for workspace management"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Notion action"""
        if action == "create_page":
            return await self._create_page(params)
        elif action == "update_page":
            return await self._update_page(params)
        elif action == "query_database":
            return await self._query_database(params)
        elif action == "create_database":
            return await self._create_database(params)
        else:
            raise ValueError(f"Unknown Notion action: {action}")
    
    async def _create_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Notion page"""
        try:
            token = params.get("token")
            parent_id = params.get("parent_id")
            title = params.get("title", "")
            content = params.get("content", [])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.notion.com/v1/pages",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Notion-Version": "2022-06-28",
                        "Content-Type": "application/json"
                    },
                    json={
                        "parent": {"page_id": parent_id} if parent_id else {"type": "workspace"},
                        "properties": {
                            "title": {
                                "title": [{"text": {"content": title}}]
                            }
                        },
                        "children": content
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("notion_page_created", page_id=result.get("id"))
            
            return {
                "success": True,
                "page_id": result.get("id"),
                "page": result
            }
        except Exception as e:
            logger.error("notion_create_page_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Notion page"""
        try:
            token = params.get("token")
            page_id = params.get("page_id")
            properties = params.get("properties", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.patch(
                    f"https://api.notion.com/v1/pages/{page_id}",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Notion-Version": "2022-06-28",
                        "Content-Type": "application/json"
                    },
                    json={"properties": properties},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "page": result
            }
        except Exception as e:
            logger.error("notion_update_page_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _query_database(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Query a Notion database"""
        try:
            token = params.get("token")
            database_id = params.get("database_id")
            filter_data = params.get("filter", {})
            sorts = params.get("sorts", [])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.notion.com/v1/databases/{database_id}/query",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Notion-Version": "2022-06-28",
                        "Content-Type": "application/json"
                    },
                    json={
                        "filter": filter_data,
                        "sorts": sorts
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "results": result.get("results", []),
                "has_more": result.get("has_more", False),
                "next_cursor": result.get("next_cursor")
            }
        except Exception as e:
            logger.error("notion_query_database_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_database(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Notion database"""
        try:
            token = params.get("token")
            parent_id = params.get("parent_id")
            title = params.get("title", "")
            properties = params.get("properties", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.notion.com/v1/databases",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Notion-Version": "2022-06-28",
                        "Content-Type": "application/json"
                    },
                    json={
                        "parent": {"page_id": parent_id},
                        "title": [{"text": {"content": title}}],
                        "properties": properties
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "database_id": result.get("id"),
                "database": result
            }
        except Exception as e:
            logger.error("notion_create_database_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Notion actions"""
        return [
            {
                "id": "create_page",
                "name": "Create Page",
                "description": "Create a new Notion page",
                "params": {
                    "token": "string (Notion API token)",
                    "parent_id": "string (optional)",
                    "title": "string",
                    "content": "array (optional)"
                }
            },
            {
                "id": "update_page",
                "name": "Update Page",
                "description": "Update a Notion page",
                "params": {
                    "token": "string",
                    "page_id": "string",
                    "properties": "object"
                }
            },
            {
                "id": "query_database",
                "name": "Query Database",
                "description": "Query a Notion database",
                "params": {
                    "token": "string",
                    "database_id": "string",
                    "filter": "object (optional)",
                    "sorts": "array (optional)"
                }
            },
            {
                "id": "create_database",
                "name": "Create Database",
                "description": "Create a new Notion database",
                "params": {
                    "token": "string",
                    "parent_id": "string",
                    "title": "string",
                    "properties": "object"
                }
            }
        ]

