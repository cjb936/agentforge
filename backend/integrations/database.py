"""
Database integration
"""

from typing import Dict, Any, List
import structlog
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class DatabaseIntegration(BaseIntegration):
    """Database integration for querying databases"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute database action"""
        if action == "query":
            return await self._execute_query(params)
        elif action == "insert":
            return await self._execute_insert(params)
        elif action == "update":
            return await self._execute_update(params)
        else:
            raise ValueError(f"Unknown database action: {action}")
    
    async def _execute_query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute database query"""
        try:
            connection_string = params.get("connection_string")
            query = params.get("query")
            query_params = params.get("params", [])
            
            if not connection_string or not query:
                return {
                    "success": False,
                    "error": "connection_string and query are required"
                }
            
            # Parse connection string to determine database type
            if connection_string.startswith("postgresql://") or connection_string.startswith("postgresql+asyncpg://"):
                # PostgreSQL with asyncpg
                if connection_string.startswith("postgresql://"):
                    connection_string = connection_string.replace("postgresql://", "postgresql+asyncpg://", 1)
                
                engine = create_async_engine(connection_string, echo=False)
                async with engine.begin() as conn:
                    result = await conn.execute(text(query), query_params if query_params else {})
                    rows = []
                    for row in result:
                        rows.append(dict(row._mapping))
                    
                    await engine.dispose()
                    
                    return {
                        "success": True,
                        "rows": rows,
                        "row_count": len(rows)
                    }
            elif connection_string.startswith("mysql://") or connection_string.startswith("mysql+aiomysql://"):
                # MySQL
                if connection_string.startswith("mysql://"):
                    connection_string = connection_string.replace("mysql://", "mysql+aiomysql://", 1)
                
                engine = create_async_engine(connection_string, echo=False)
                async with engine.begin() as conn:
                    result = await conn.execute(text(query), query_params if query_params else {})
                    rows = []
                    for row in result:
                        rows.append(dict(row._mapping))
                    
                    await engine.dispose()
                    
                    return {
                        "success": True,
                        "rows": rows,
                        "row_count": len(rows)
                    }
            else:
                # Try SQLAlchemy generic connection
                engine = create_async_engine(connection_string, echo=False)
                async with engine.begin() as conn:
                    result = await conn.execute(text(query), query_params if query_params else {})
                    rows = []
                    for row in result:
                        rows.append(dict(row._mapping))
                    
                    await engine.dispose()
                    
                    return {
                        "success": True,
                        "rows": rows,
                        "row_count": len(rows)
                    }
        except Exception as e:
            logger.error("database_query_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_insert(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute database insert"""
        try:
            connection_string = params.get("connection_string")
            table = params.get("table")
            data = params.get("data", {})
            
            if not connection_string or not table or not data:
                return {
                    "success": False,
                    "error": "connection_string, table, and data are required"
                }
            
            # Build INSERT query
            columns = list(data.keys())
            placeholders = ", ".join([f":{col}" for col in columns])
            query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders}) RETURNING id"
            
            # For databases that don't support RETURNING, use a different approach
            if "mysql" in connection_string.lower():
                query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
            
            engine = create_async_engine(connection_string, echo=False)
            async with engine.begin() as conn:
                result = await conn.execute(text(query), data)
                
                # Try to get inserted ID
                inserted_id = None
                if "RETURNING" in query.upper():
                    row = result.fetchone()
                    if row:
                        inserted_id = row[0]
                else:
                    # For MySQL, get last insert ID
                    if "mysql" in connection_string.lower():
                        result_id = await conn.execute(text("SELECT LAST_INSERT_ID()"))
                        row = result_id.fetchone()
                        if row:
                            inserted_id = row[0]
                
                await conn.commit()
                await engine.dispose()
                
                return {
                    "success": True,
                    "inserted_id": inserted_id,
                    "rows_affected": result.rowcount
                }
        except Exception as e:
            logger.error("database_insert_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_update(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute database update"""
        try:
            connection_string = params.get("connection_string")
            table = params.get("table")
            data = params.get("data", {})
            where = params.get("where", {})
            
            if not connection_string or not table or not data:
                return {
                    "success": False,
                    "error": "connection_string, table, and data are required"
                }
            
            # Build UPDATE query
            set_clauses = [f"{col} = :{col}" for col in data.keys()]
            set_clause = ", ".join(set_clauses)
            
            where_clause = ""
            where_params = {}
            if where:
                where_conditions = []
                for key, value in where.items():
                    where_conditions.append(f"{key} = :where_{key}")
                    where_params[f"where_{key}"] = value
                where_clause = "WHERE " + " AND ".join(where_conditions)
            
            query = f"UPDATE {table} SET {set_clause} {where_clause}"
            
            # Combine data and where params
            all_params = {**data, **where_params}
            
            engine = create_async_engine(connection_string, echo=False)
            async with engine.begin() as conn:
                result = await conn.execute(text(query), all_params)
                await conn.commit()
                await engine.dispose()
                
                return {
                    "success": True,
                    "rows_affected": result.rowcount
                }
        except Exception as e:
            logger.error("database_update_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available database actions"""
        return [
            {
                "id": "query",
                "name": "Query Database",
                "description": "Execute a SELECT query",
                "params": {
                    "connection_string": "string",
                    "query": "string (SQL)",
                    "params": "array (optional, query parameters)"
                }
            },
            {
                "id": "insert",
                "name": "Insert Data",
                "description": "Insert data into database",
                "params": {
                    "connection_string": "string",
                    "table": "string",
                    "data": "object"
                }
            },
            {
                "id": "update",
                "name": "Update Data",
                "description": "Update data in database",
                "params": {
                    "connection_string": "string",
                    "table": "string",
                    "data": "object",
                    "where": "object (conditions)"
                }
            }
        ]

