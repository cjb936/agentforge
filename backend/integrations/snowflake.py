"""
Snowflake integration
"""

import httpx
from typing import Dict, Any, List
import structlog
import base64
import json

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class SnowflakeIntegration(BaseIntegration):
    """Snowflake integration for data warehouse operations"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Snowflake action"""
        if action == "execute_query":
            return await self._execute_query(params)
        elif action == "create_table":
            return await self._create_table(params)
        elif action == "insert_data":
            return await self._insert_data(params)
        else:
            raise ValueError(f"Unknown Snowflake action: {action}")
    
    def _get_auth_token(self, params: Dict[str, Any]) -> str:
        """Get Snowflake authentication token"""
        account = params.get("account")
        username = params.get("username")
        password = params.get("password")
        
        # In production, would use proper Snowflake authentication
        # This is a simplified version
        credentials = f"{username}:{password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return encoded
    
    async def _execute_query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a SQL query in Snowflake"""
        try:
            account = params.get("account")
            username = params.get("username")
            password = params.get("password")
            database = params.get("database")
            warehouse = params.get("warehouse")
            query = params.get("query", "")
            
            # Snowflake REST API endpoint
            url = f"https://{account}.snowflakecomputing.com/api/v2/statements"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers={
                        "Authorization": f"Basic {self._get_auth_token(params)}",
                        "Content-Type": "application/json",
                        "X-Snowflake-Authorization-Token-Type": "KEYPAIR_JWT"
                    },
                    json={
                        "statement": query,
                        "database": database,
                        "warehouse": warehouse
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "data": result.get("data", []),
                "row_count": result.get("rowCount", 0)
            }
        except Exception as e:
            logger.error("snowflake_query_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_table(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Snowflake table"""
        try:
            table_name = params.get("table_name")
            schema = params.get("schema", {})
            
            # Build CREATE TABLE query
            columns = ", ".join([
                f"{col_name} {col_type}"
                for col_name, col_type in schema.items()
            ])
            
            query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns})"
            
            # Execute query
            result = await self._execute_query({
                **params,
                "query": query
            })
            
            return result
        except Exception as e:
            logger.error("snowflake_create_table_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _insert_data(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Insert data into Snowflake table"""
        try:
            table_name = params.get("table_name")
            data = params.get("data", [])
            
            if not data:
                return {
                    "success": False,
                    "error": "No data provided"
                }
            
            # Build INSERT query
            columns = list(data[0].keys())
            values = ", ".join([
                f"({', '.join([repr(v) for v in row.values()])})"
                for row in data
            ])
            
            query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES {values}"
            
            # Execute query
            result = await self._execute_query({
                **params,
                "query": query
            })
            
            return result
        except Exception as e:
            logger.error("snowflake_insert_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Snowflake actions"""
        return [
            {
                "id": "execute_query",
                "name": "Execute Query",
                "description": "Execute a SQL query in Snowflake",
                "params": {
                    "account": "string (Snowflake account identifier)",
                    "username": "string",
                    "password": "string",
                    "database": "string",
                    "warehouse": "string",
                    "query": "string (SQL query)"
                }
            },
            {
                "id": "create_table",
                "name": "Create Table",
                "description": "Create a new table",
                "params": {
                    "table_name": "string",
                    "schema": "object (column_name: type)",
                    "account": "string",
                    "username": "string",
                    "password": "string",
                    "database": "string",
                    "warehouse": "string"
                }
            },
            {
                "id": "insert_data",
                "name": "Insert Data",
                "description": "Insert data into a table",
                "params": {
                    "table_name": "string",
                    "data": "array (array of objects)",
                    "account": "string",
                    "username": "string",
                    "password": "string",
                    "database": "string",
                    "warehouse": "string"
                }
            }
        ]

