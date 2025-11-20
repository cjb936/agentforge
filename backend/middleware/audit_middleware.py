"""
Audit logging middleware
"""

from fastapi import Request
from typing import Callable
import structlog
from datetime import datetime

from core.database import AsyncSessionLocal
from models.audit_log import AuditLog

logger = structlog.get_logger()


async def audit_middleware(request: Request, call_next: Callable):
    """Log all API requests for audit"""
    # Skip health checks and static files
    if request.url.path in ["/health", "/", "/api/docs", "/api/redoc"]:
        return await call_next(request)
    
    start_time = datetime.utcnow()
    user_id = None
    
    # Try to get user from request state (set by auth middleware)
    if hasattr(request.state, "user"):
        user_id = request.state.user.get("user_id")
    
    # Process request
    response = await call_next(request)
    
    # Log audit entry
    try:
        async with AsyncSessionLocal() as db:
            audit_log = AuditLog(
                user_id=user_id or "anonymous",
                action=request.method,
                resource_type=request.url.path.split("/")[-2] if len(request.url.path.split("/")) > 2 else "unknown",
                resource_id=None,  # Would extract from path/body
                details={
                    "path": request.url.path,
                    "method": request.method,
                    "status_code": response.status_code
                },
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                status="success" if response.status_code < 400 else "failure"
            )
            db.add(audit_log)
            await db.commit()
    except Exception as e:
        logger.warning("audit_logging_failed", error=str(e))
    
    return response

