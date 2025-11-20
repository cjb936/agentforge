"""
Monday.com integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class MondayIntegration(BaseIntegration):
    """Monday.com integration for project management"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Monday.com action"""
        if action == "create_item":
            return await self._create_item(params)
        elif action == "get_item":
            return await self._get_item(params)
        elif action == "update_item":
            return await self._update_item(params)
        elif action == "query_board":
            return await self._query_board(params)
        else:
            raise ValueError(f"Unknown Monday.com action: {action}")
    
    async def _create_item(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Monday.com item"""
        try:
            api_key = params.get("api_key")
            board_id = params.get("board_id")
            item_name = params.get("item_name", "")
            column_values = params.get("column_values", {})
            
            query = f"""
            mutation {{
                create_item (board_id: {board_id}, item_name: "{item_name}", column_values: {self._format_column_values(column_values)}) {{
                    id
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.monday.com/v2",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "item_id": result.get("data", {}).get("create_item", {}).get("id"),
                "result": result
            }
        except Exception as e:
            logger.error("monday_create_item_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_item(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Monday.com item"""
        try:
            api_key = params.get("api_key")
            item_id = params.get("item_id")
            
            query = f"""
            {{
                items (ids: [{item_id}]) {{
                    id
                    name
                    column_values {{
                        id
                        text
                        value
                    }}
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.monday.com/v2",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "item": result.get("data", {}).get("items", [{}])[0]
            }
        except Exception as e:
            logger.error("monday_get_item_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_item(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Monday.com item"""
        try:
            api_key = params.get("api_key")
            item_id = params.get("item_id")
            column_values = params.get("column_values", {})
            
            query = f"""
            mutation {{
                change_multiple_column_values (item_id: {item_id}, board_id: {params.get("board_id")}, column_values: {self._format_column_values(column_values)}) {{
                    id
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.monday.com/v2",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            logger.error("monday_update_item_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _query_board(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Query a Monday.com board"""
        try:
            api_key = params.get("api_key")
            board_id = params.get("board_id")
            
            query = f"""
            {{
                boards (ids: [{board_id}]) {{
                    id
                    name
                    items {{
                        id
                        name
                        column_values {{
                            id
                            text
                        }}
                    }}
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.monday.com/v2",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "board": result.get("data", {}).get("boards", [{}])[0]
            }
        except Exception as e:
            logger.error("monday_query_board_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def _format_column_values(self, column_values: Dict[str, Any]) -> str:
        """Format column values for GraphQL"""
        import json
        formatted = json.dumps(json.dumps(column_values))
        return formatted
    
    def get_available_actions(self) -> list:
        """Get available Monday.com actions"""
        return [
            {
                "id": "create_item",
                "name": "Create Item",
                "description": "Create a new item on a board",
                "params": {
                    "api_key": "string (Monday.com API key)",
                    "board_id": "string",
                    "item_name": "string",
                    "column_values": "object (optional)"
                }
            },
            {
                "id": "get_item",
                "name": "Get Item",
                "description": "Get an item by ID",
                "params": {
                    "api_key": "string",
                    "item_id": "string"
                }
            },
            {
                "id": "update_item",
                "name": "Update Item",
                "description": "Update an item",
                "params": {
                    "api_key": "string",
                    "item_id": "string",
                    "board_id": "string",
                    "column_values": "object"
                }
            },
            {
                "id": "query_board",
                "name": "Query Board",
                "description": "Query a board and its items",
                "params": {
                    "api_key": "string",
                    "board_id": "string"
                }
            }
        ]

