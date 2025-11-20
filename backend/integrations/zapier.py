"""
Zapier integration for connecting to Zapier workflows
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class ZapierIntegration(BaseIntegration):
    """Zapier integration for webhook triggers"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Zapier action"""
        if action == "trigger_webhook":
            return await self._trigger_webhook(params)
        else:
            raise ValueError(f"Unknown Zapier action: {action}")
    
    async def _trigger_webhook(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger a Zapier webhook"""
        try:
            webhook_url = params.get("webhook_url")
            data = params.get("data", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook_url,
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"status": "success"}
            
            logger.info("zapier_webhook_triggered")
            
            return {
                "success": True,
                "response": result
            }
        except Exception as e:
            logger.error("zapier_trigger_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Zapier actions"""
        return [
            {
                "id": "trigger_webhook",
                "name": "Trigger Webhook",
                "description": "Trigger a Zapier webhook",
                "params": {
                    "webhook_url": "string (Zapier webhook URL)",
                    "data": "object (data to send)"
                }
            }
        ]

