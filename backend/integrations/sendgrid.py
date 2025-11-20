"""
SendGrid integration
"""

import httpx
from typing import Dict, Any, List
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class SendGridIntegration(BaseIntegration):
    """SendGrid integration for email sending"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute SendGrid action"""
        if action == "send_email":
            return await self._send_email(params)
        elif action == "send_bulk_email":
            return await self._send_bulk_email(params)
        elif action == "get_email_stats":
            return await self._get_email_stats(params)
        else:
            raise ValueError(f"Unknown SendGrid action: {action}")
    
    async def _send_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send an email via SendGrid"""
        try:
            api_key = params.get("api_key")
            to_email = params.get("to_email")
            from_email = params.get("from_email")
            subject = params.get("subject", "")
            content = params.get("content", "")
            content_type = params.get("content_type", "text/plain")
            
            payload = {
                "personalizations": [{
                    "to": [{"email": to_email}]
                }],
                "from": {"email": from_email},
                "subject": subject,
                "content": [{
                    "type": content_type,
                    "value": content
                }]
            }
            
            # Add CC/BCC if provided
            if params.get("cc"):
                payload["personalizations"][0]["cc"] = [{"email": e} for e in params["cc"]]
            if params.get("bcc"):
                payload["personalizations"][0]["bcc"] = [{"email": e} for e in params["bcc"]]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.sendgrid.com/v3/mail/send",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
            
            return {
                "success": True,
                "message": "Email sent successfully"
            }
        except Exception as e:
            logger.error("sendgrid_send_email_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_bulk_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send bulk emails via SendGrid"""
        try:
            api_key = params.get("api_key")
            recipients = params.get("recipients", [])
            from_email = params.get("from_email")
            subject = params.get("subject", "")
            content = params.get("content", "")
            content_type = params.get("content_type", "text/plain")
            
            personalizations = [
                {"to": [{"email": recipient}]}
                for recipient in recipients
            ]
            
            payload = {
                "personalizations": personalizations,
                "from": {"email": from_email},
                "subject": subject,
                "content": [{
                    "type": content_type,
                    "value": content
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.sendgrid.com/v3/mail/send",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
            
            return {
                "success": True,
                "message": f"Bulk email sent to {len(recipients)} recipients"
            }
        except Exception as e:
            logger.error("sendgrid_bulk_email_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_email_stats(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get email statistics from SendGrid"""
        try:
            api_key = params.get("api_key")
            start_date = params.get("start_date")
            end_date = params.get("end_date")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.sendgrid.com/v3/stats",
                    headers={
                        "Authorization": f"Bearer {api_key}"
                    },
                    params={
                        "start_date": start_date,
                        "end_date": end_date,
                        "aggregated_by": "day"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "stats": result
            }
        except Exception as e:
            logger.error("sendgrid_get_stats_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available SendGrid actions"""
        return [
            {
                "id": "send_email",
                "name": "Send Email",
                "description": "Send an email via SendGrid",
                "params": {
                    "api_key": "string (SendGrid API key)",
                    "to_email": "string",
                    "from_email": "string",
                    "subject": "string",
                    "content": "string",
                    "content_type": "string (text/plain or text/html, optional)",
                    "cc": "array (optional)",
                    "bcc": "array (optional)"
                }
            },
            {
                "id": "send_bulk_email",
                "name": "Send Bulk Email",
                "description": "Send bulk emails to multiple recipients",
                "params": {
                    "api_key": "string",
                    "recipients": "array (email addresses)",
                    "from_email": "string",
                    "subject": "string",
                    "content": "string",
                    "content_type": "string (optional)"
                }
            },
            {
                "id": "get_email_stats",
                "name": "Get Email Stats",
                "description": "Get email statistics",
                "params": {
                    "api_key": "string",
                    "start_date": "string (YYYY-MM-DD)",
                    "end_date": "string (YYYY-MM-DD)"
                }
            }
        ]

