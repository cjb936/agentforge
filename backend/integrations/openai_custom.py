"""
OpenAI Custom integration for advanced OpenAI features
"""

import httpx
from typing import Dict, Any, List
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class OpenAICustomIntegration(BaseIntegration):
    """Advanced OpenAI integration with custom features"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute OpenAI action"""
        if action == "create_assistant":
            return await self._create_assistant(params)
        elif action == "create_thread":
            return await self._create_thread(params)
        elif action == "create_run":
            return await self._create_run(params)
        elif action == "upload_file":
            return await self._upload_file(params)
        else:
            raise ValueError(f"Unknown OpenAI action: {action}")
    
    async def _create_assistant(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create an OpenAI assistant"""
        try:
            api_key = params.get("api_key")
            name = params.get("name", "Assistant")
            instructions = params.get("instructions", "")
            model = params.get("model", "gpt-4-turbo-preview")
            tools = params.get("tools", [])
            file_ids = params.get("file_ids", [])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/assistants",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "OpenAI-Beta": "assistants=v2",
                        "Content-Type": "application/json"
                    },
                    json={
                        "name": name,
                        "instructions": instructions,
                        "model": model,
                        "tools": tools,
                        "file_ids": file_ids
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "assistant_id": result.get("id"),
                "assistant": result
            }
        except Exception as e:
            logger.error("openai_create_assistant_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_thread(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a conversation thread"""
        try:
            api_key = params.get("api_key")
            messages = params.get("messages", [])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/threads",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "OpenAI-Beta": "assistants=v2",
                        "Content-Type": "application/json"
                    },
                    json={"messages": messages},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "thread_id": result.get("id"),
                "thread": result
            }
        except Exception as e:
            logger.error("openai_create_thread_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a run in a thread"""
        try:
            api_key = params.get("api_key")
            thread_id = params.get("thread_id")
            assistant_id = params.get("assistant_id")
            instructions = params.get("instructions")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.openai.com/v1/threads/{thread_id}/runs",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "OpenAI-Beta": "assistants=v2",
                        "Content-Type": "application/json"
                    },
                    json={
                        "assistant_id": assistant_id,
                        "instructions": instructions
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "run_id": result.get("id"),
                "run": result
            }
        except Exception as e:
            logger.error("openai_create_run_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _upload_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Upload a file to OpenAI"""
        try:
            api_key = params.get("api_key")
            file_path = params.get("file_path")
            purpose = params.get("purpose", "assistants")
            
            # Read file
            with open(file_path, "rb") as f:
                file_data = f.read()
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/files",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    files={
                        "file": (file_path.split("/")[-1], file_data)
                    },
                    data={"purpose": purpose},
                    timeout=120.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "file_id": result.get("id"),
                "file": result
            }
        except Exception as e:
            logger.error("openai_upload_file_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available OpenAI actions"""
        return [
            {
                "id": "create_assistant",
                "name": "Create Assistant",
                "description": "Create an OpenAI assistant",
                "params": {
                    "api_key": "string",
                    "name": "string",
                    "instructions": "string",
                    "model": "string",
                    "tools": "array (optional)",
                    "file_ids": "array (optional)"
                }
            },
            {
                "id": "create_thread",
                "name": "Create Thread",
                "description": "Create a conversation thread",
                "params": {
                    "api_key": "string",
                    "messages": "array (optional)"
                }
            },
            {
                "id": "create_run",
                "name": "Create Run",
                "description": "Create a run in a thread",
                "params": {
                    "api_key": "string",
                    "thread_id": "string",
                    "assistant_id": "string",
                    "instructions": "string (optional)"
                }
            },
            {
                "id": "upload_file",
                "name": "Upload File",
                "description": "Upload a file to OpenAI",
                "params": {
                    "api_key": "string",
                    "file_path": "string",
                    "purpose": "string (optional)"
                }
            }
        ]

