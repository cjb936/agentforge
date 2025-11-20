"""
Google Sheets integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class GoogleSheetsIntegration(BaseIntegration):
    """Google Sheets integration for spreadsheet operations"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Google Sheets action"""
        if action == "read_range":
            return await self._read_range(params)
        elif action == "write_range":
            return await self._write_range(params)
        elif action == "append_row":
            return await self._append_row(params)
        elif action == "clear_range":
            return await self._clear_range(params)
        else:
            raise ValueError(f"Unknown Google Sheets action: {action}")
    
    async def _read_range(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Read data from a range"""
        try:
            access_token = params.get("access_token")
            spreadsheet_id = params.get("spreadsheet_id")
            range_name = params.get("range")  # e.g., "Sheet1!A1:C10"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{range_name}",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "values": result.get("values", []),
                "range": result.get("range")
            }
        except Exception as e:
            logger.error("googlesheets_read_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _write_range(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Write data to a range"""
        try:
            access_token = params.get("access_token")
            spreadsheet_id = params.get("spreadsheet_id")
            range_name = params.get("range")
            values = params.get("values")  # 2D array
            
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{range_name}",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "values": values
                    },
                    params={"valueInputOption": "USER_ENTERED"},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "updated_cells": result.get("updatedCells", 0),
                "updated_rows": result.get("updatedRows", 0),
                "updated_columns": result.get("updatedColumns", 0)
            }
        except Exception as e:
            logger.error("googlesheets_write_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _append_row(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Append a row to a sheet"""
        try:
            access_token = params.get("access_token")
            spreadsheet_id = params.get("spreadsheet_id")
            range_name = params.get("range")  # e.g., "Sheet1!A:A"
            values = params.get("values")  # 1D array
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{range_name}:append",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "values": [values]  # Wrap in 2D array
                    },
                    params={"valueInputOption": "USER_ENTERED"},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "updated_cells": result.get("updates", {}).get("updatedCells", 0),
                "updated_rows": result.get("updates", {}).get("updatedRows", 0)
            }
        except Exception as e:
            logger.error("googlesheets_append_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _clear_range(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Clear data from a range"""
        try:
            access_token = params.get("access_token")
            spreadsheet_id = params.get("spreadsheet_id")
            range_name = params.get("range")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{range_name}:clear",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "cleared_range": result.get("clearedRange")
            }
        except Exception as e:
            logger.error("googlesheets_clear_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Google Sheets actions"""
        return [
            {
                "id": "read_range",
                "name": "Read Range",
                "description": "Read data from a range",
                "params": {
                    "access_token": "string (OAuth token)",
                    "spreadsheet_id": "string",
                    "range": "string (e.g., Sheet1!A1:C10)"
                }
            },
            {
                "id": "write_range",
                "name": "Write Range",
                "description": "Write data to a range",
                "params": {
                    "access_token": "string",
                    "spreadsheet_id": "string",
                    "range": "string",
                    "values": "array (2D array of values)"
                }
            },
            {
                "id": "append_row",
                "name": "Append Row",
                "description": "Append a row to a sheet",
                "params": {
                    "access_token": "string",
                    "spreadsheet_id": "string",
                    "range": "string (e.g., Sheet1!A:A)",
                    "values": "array (1D array of values)"
                }
            },
            {
                "id": "clear_range",
                "name": "Clear Range",
                "description": "Clear data from a range",
                "params": {
                    "access_token": "string",
                    "spreadsheet_id": "string",
                    "range": "string"
                }
            }
        ]

