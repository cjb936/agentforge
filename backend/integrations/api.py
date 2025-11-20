"""
REST API integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class APIIntegration(BaseIntegration):
    """REST API integration for making HTTP requests"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute API action"""
        if action == "request":
            return await self._make_request(params)
        else:
            raise ValueError(f"Unknown API action: {action}")
    
    async def _make_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make HTTP request"""
        try:
            method = params.get("method", "GET").upper()
            url = params.get("url")
            headers = params.get("headers", {})
            body = params.get("body")
            timeout = params.get("timeout", 30)
            
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=body if isinstance(body, dict) else None,
                    content=body if not isinstance(body, dict) else None
                )
                
                result = {
                    "success": response.is_success,
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "body": response.text
                }
                
                # Try to parse JSON
                try:
                    result["json"] = response.json()
                except:
                    pass
                
                return result
                
        except Exception as e:
            logger.error("api_request_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available API actions"""
        return [
            {
                "id": "request",
                "name": "HTTP Request",
                "description": "Make an HTTP request to any REST API",
                "params": {
                    "method": "string (GET, POST, PUT, DELETE, etc.)",
                    "url": "string",
                    "headers": "object (optional)",
                    "body": "object or string (optional)",
                    "timeout": "number (optional, seconds)"
                }
            }
        ]

