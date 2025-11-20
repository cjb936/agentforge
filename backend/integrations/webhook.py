"""
Webhook integration
"""

import httpx
from typing import Dict, Any, Optional
import structlog
from datetime import datetime

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class WebhookIntegration(BaseIntegration):
    """Webhook integration for triggering and receiving webhooks"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute webhook action"""
        if action == "trigger":
            return await self._trigger_webhook(params)
        elif action == "receive":
            return await self._receive_webhook(params)
        else:
            raise ValueError(f"Unknown webhook action: {action}")
    
    async def _trigger_webhook(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger a webhook"""
        try:
            url = params.get("url")
            method = params.get("method", "POST")
            headers = params.get("headers", {})
            body = params.get("body", {})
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
                    "body": response.text,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                # Try to parse JSON
                try:
                    result["json"] = response.json()
                except:
                    pass
                
                return result
                
        except Exception as e:
            logger.error("webhook_trigger_failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _receive_webhook(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Receive and process a webhook (for webhook endpoints)"""
        # This would typically be handled by a webhook endpoint
        # that stores incoming webhooks for processing
        return {
            "success": True,
            "message": "Webhook received",
            "data": params,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_available_actions(self) -> list:
        """Get available webhook actions"""
        return [
            {
                "id": "trigger",
                "name": "Trigger Webhook",
                "description": "Trigger a webhook URL",
                "params": {
                    "url": "string (webhook URL)",
                    "method": "string (HTTP method, default: POST)",
                    "headers": "object (optional)",
                    "body": "object or string (optional)",
                    "timeout": "number (optional, seconds)"
                }
            },
            {
                "id": "receive",
                "name": "Receive Webhook",
                "description": "Process an incoming webhook",
                "params": {
                    "data": "object (webhook payload)"
                }
            }
        ]

