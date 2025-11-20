"""
Twilio integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class TwilioIntegration(BaseIntegration):
    """Twilio integration for SMS and voice"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Twilio action"""
        if action == "send_sms":
            return await self._send_sms(params)
        elif action == "make_call":
            return await self._make_call(params)
        elif action == "send_whatsapp":
            return await self._send_whatsapp(params)
        elif action == "get_messages":
            return await self._get_messages(params)
        else:
            raise ValueError(f"Unknown Twilio action: {action}")
    
    async def _send_sms(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send an SMS via Twilio"""
        try:
            account_sid = params.get("account_sid")
            auth_token = params.get("auth_token")
            from_number = params.get("from_number")
            to_number = params.get("to_number")
            message = params.get("message", "")
            
            import base64
            credentials = f"{account_sid}:{auth_token}"
            encoded = base64.b64encode(credentials.encode()).decode()
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json",
                    headers={
                        "Authorization": f"Basic {encoded}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data={
                        "From": from_number,
                        "To": to_number,
                        "Body": message
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "message_sid": result.get("sid"),
                "status": result.get("status"),
                "message": result
            }
        except Exception as e:
            logger.error("twilio_send_sms_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _make_call(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make a phone call via Twilio"""
        try:
            account_sid = params.get("account_sid")
            auth_token = params.get("auth_token")
            from_number = params.get("from_number")
            to_number = params.get("to_number")
            url = params.get("url")  # TwiML URL or TwiML content
            
            import base64
            credentials = f"{account_sid}:{auth_token}"
            encoded = base64.b64encode(credentials.encode()).decode()
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Calls.json",
                    headers={
                        "Authorization": f"Basic {encoded}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data={
                        "From": from_number,
                        "To": to_number,
                        "Url": url
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "call_sid": result.get("sid"),
                "status": result.get("status"),
                "call": result
            }
        except Exception as e:
            logger.error("twilio_make_call_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_whatsapp(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a WhatsApp message via Twilio"""
        try:
            account_sid = params.get("account_sid")
            auth_token = params.get("auth_token")
            from_number = params.get("from_number")  # whatsapp:+14155238886
            to_number = params.get("to_number")  # whatsapp:+1234567890
            message = params.get("message", "")
            
            import base64
            credentials = f"{account_sid}:{auth_token}"
            encoded = base64.b64encode(credentials.encode()).decode()
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json",
                    headers={
                        "Authorization": f"Basic {encoded}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    data={
                        "From": from_number,
                        "To": to_number,
                        "Body": message
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "message_sid": result.get("sid"),
                "status": result.get("status")
            }
        except Exception as e:
            logger.error("twilio_send_whatsapp_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_messages(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get SMS messages"""
        try:
            account_sid = params.get("account_sid")
            auth_token = params.get("auth_token")
            limit = params.get("limit", 20)
            
            import base64
            credentials = f"{account_sid}:{auth_token}"
            encoded = base64.b64encode(credentials.encode()).decode()
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json",
                    headers={
                        "Authorization": f"Basic {encoded}"
                    },
                    params={"PageSize": min(limit, 1000)},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "messages": result.get("messages", []),
                "total": len(result.get("messages", []))
            }
        except Exception as e:
            logger.error("twilio_get_messages_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Twilio actions"""
        return [
            {
                "id": "send_sms",
                "name": "Send SMS",
                "description": "Send an SMS message",
                "params": {
                    "account_sid": "string (Twilio Account SID)",
                    "auth_token": "string (Twilio Auth Token)",
                    "from_number": "string (Twilio phone number)",
                    "to_number": "string (recipient phone number)",
                    "message": "string"
                }
            },
            {
                "id": "make_call",
                "name": "Make Call",
                "description": "Make a phone call",
                "params": {
                    "account_sid": "string",
                    "auth_token": "string",
                    "from_number": "string",
                    "to_number": "string",
                    "url": "string (TwiML URL)"
                }
            },
            {
                "id": "send_whatsapp",
                "name": "Send WhatsApp",
                "description": "Send a WhatsApp message",
                "params": {
                    "account_sid": "string",
                    "auth_token": "string",
                    "from_number": "string (whatsapp:+14155238886)",
                    "to_number": "string (whatsapp:+1234567890)",
                    "message": "string"
                }
            },
            {
                "id": "get_messages",
                "name": "Get Messages",
                "description": "Get SMS messages",
                "params": {
                    "account_sid": "string",
                    "auth_token": "string",
                    "limit": "number (optional)"
                }
            }
        ]

