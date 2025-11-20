"""
Email integration
"""

import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class EmailIntegration(BaseIntegration):
    """Email integration for sending/receiving emails"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute email action"""
        if action == "send":
            return await self._send_email(params)
        elif action == "read":
            return await self._read_emails(params)
        else:
            raise ValueError(f"Unknown email action: {action}")
    
    async def _send_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send an email"""
        try:
            smtp_server = params.get("smtp_server", "smtp.gmail.com")
            smtp_port = params.get("smtp_port", 587)
            username = params.get("username")
            password = params.get("password")
            to_email = params.get("to")
            subject = params.get("subject", "")
            body = params.get("body", "")
            
            msg = MIMEMultipart()
            msg["From"] = username
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))
            
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(username, password)
                server.send_message(msg)
            
            logger.info("email_sent", to=to_email, subject=subject)
            
            return {
                "success": True,
                "message": "Email sent successfully"
            }
        except Exception as e:
            logger.error("email_send_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _read_emails(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Read emails from IMAP server"""
        try:
            imap_server = params.get("imap_server", "imap.gmail.com")
            imap_port = params.get("imap_port", 993)
            username = params.get("username")
            password = params.get("password")
            limit = params.get("limit", 10)
            folder = params.get("folder", "INBOX")
            
            if not username or not password:
                return {
                    "success": False,
                    "error": "username and password are required"
                }
            
            # Connect to IMAP server
            mail = imaplib.IMAP4_SSL(imap_server, imap_port)
            mail.login(username, password)
            mail.select(folder)
            
            # Search for emails
            status, messages = mail.search(None, "ALL")
            if status != "OK":
                mail.close()
                mail.logout()
                return {
                    "success": False,
                    "error": "Failed to search emails"
                }
            
            # Get email IDs
            email_ids = messages[0].split()
            email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
            
            emails = []
            for email_id in reversed(email_ids):
                try:
                    status, msg_data = mail.fetch(email_id, "(RFC822)")
                    if status != "OK":
                        continue
                    
                    raw_email = msg_data[0][1]
                    email_message = email.message_from_bytes(raw_email)
                    
                    # Extract email data
                    email_data = {
                        "id": email_id.decode(),
                        "subject": email_message.get("Subject", ""),
                        "from": email_message.get("From", ""),
                        "to": email_message.get("To", ""),
                        "date": email_message.get("Date", ""),
                        "body": "",
                        "attachments": []
                    }
                    
                    # Extract body
                    if email_message.is_multipart():
                        for part in email_message.walk():
                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))
                            
                            if "attachment" in content_disposition:
                                # Handle attachment
                                filename = part.get_filename()
                                if filename:
                                    email_data["attachments"].append({
                                        "filename": filename,
                                        "content_type": content_type
                                    })
                            elif content_type == "text/plain":
                                body = part.get_payload(decode=True)
                                if body:
                                    email_data["body"] = body.decode(errors="ignore")
                            elif content_type == "text/html" and not email_data["body"]:
                                body = part.get_payload(decode=True)
                                if body:
                                    email_data["body"] = body.decode(errors="ignore")
                    else:
                        body = email_message.get_payload(decode=True)
                        if body:
                            email_data["body"] = body.decode(errors="ignore")
                    
                    emails.append(email_data)
                except Exception as e:
                    logger.warning("email_parse_failed", email_id=email_id, error=str(e))
                    continue
            
            mail.close()
            mail.logout()
            
            logger.info("emails_read", count=len(emails), folder=folder)
            
            return {
                "success": True,
                "emails": emails,
                "count": len(emails)
            }
        except Exception as e:
            logger.error("email_read_failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "emails": []
            }
    
    def get_available_actions(self) -> list:
        """Get available email actions"""
        return [
            {
                "id": "send",
                "name": "Send Email",
                "description": "Send an email",
                "params": {
                    "to": "string",
                    "subject": "string",
                    "body": "string",
                    "smtp_server": "string (optional)",
                    "smtp_port": "number (optional)",
                    "username": "string",
                    "password": "string"
                }
            },
            {
                "id": "read",
                "name": "Read Emails",
                "description": "Read emails from inbox",
                "params": {
                    "imap_server": "string",
                    "username": "string",
                    "password": "string",
                    "limit": "number (optional)"
                }
            }
        ]

