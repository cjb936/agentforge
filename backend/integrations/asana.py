"""
Asana integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class AsanaIntegration(BaseIntegration):
    """Asana integration for task management"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Asana action"""
        if action == "create_task":
            return await self._create_task(params)
        elif action == "get_task":
            return await self._get_task(params)
        elif action == "update_task":
            return await self._update_task(params)
        elif action == "get_projects":
            return await self._get_projects(params)
        else:
            raise ValueError(f"Unknown Asana action: {action}")
    
    async def _create_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create an Asana task"""
        try:
            access_token = params.get("access_token")
            workspace_id = params.get("workspace_id")
            name = params.get("name", "")
            notes = params.get("notes", "")
            project_id = params.get("project_id")
            
            payload = {
                "data": {
                    "name": name,
                    "notes": notes,
                    "workspace": workspace_id
                }
            }
            
            if project_id:
                payload["data"]["projects"] = [project_id]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://app.asana.com/api/1.0/tasks",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "task_id": result.get("data", {}).get("gid"),
                "task": result.get("data", {})
            }
        except Exception as e:
            logger.error("asana_create_task_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get an Asana task"""
        try:
            access_token = params.get("access_token")
            task_id = params.get("task_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://app.asana.com/api/1.0/tasks/{task_id}",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "task": result.get("data", {})
            }
        except Exception as e:
            logger.error("asana_get_task_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update an Asana task"""
        try:
            access_token = params.get("access_token")
            task_id = params.get("task_id")
            updates = params.get("updates", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://app.asana.com/api/1.0/tasks/{task_id}",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json={"data": updates},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "task": result.get("data", {})
            }
        except Exception as e:
            logger.error("asana_update_task_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_projects(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get Asana projects"""
        try:
            access_token = params.get("access_token")
            workspace_id = params.get("workspace_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://app.asana.com/api/1.0/projects",
                    headers={
                        "Authorization": f"Bearer {access_token}"
                    },
                    params={
                        "workspace": workspace_id,
                        "opt_fields": "name,id"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "projects": result.get("data", [])
            }
        except Exception as e:
            logger.error("asana_get_projects_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Asana actions"""
        return [
            {
                "id": "create_task",
                "name": "Create Task",
                "description": "Create a new Asana task",
                "params": {
                    "access_token": "string (Asana access token)",
                    "workspace_id": "string",
                    "name": "string",
                    "notes": "string (optional)",
                    "project_id": "string (optional)"
                }
            },
            {
                "id": "get_task",
                "name": "Get Task",
                "description": "Get an Asana task by ID",
                "params": {
                    "access_token": "string",
                    "task_id": "string"
                }
            },
            {
                "id": "update_task",
                "name": "Update Task",
                "description": "Update an Asana task",
                "params": {
                    "access_token": "string",
                    "task_id": "string",
                    "updates": "object"
                }
            },
            {
                "id": "get_projects",
                "name": "Get Projects",
                "description": "Get list of Asana projects",
                "params": {
                    "access_token": "string",
                    "workspace_id": "string"
                }
            }
        ]

