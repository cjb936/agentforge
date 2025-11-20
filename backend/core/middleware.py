"""
Custom middleware for rate limiting and request processing
"""

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import time
import structlog
from typing import Dict, Optional
from datetime import datetime, timedelta
import redis.asyncio as redis

from core.monitoring import api_requests, api_request_duration
from core.config import settings

logger = structlog.get_logger()

# Redis client for distributed rate limiting
_redis_client: Optional[redis.Redis] = None


async def get_redis_client() -> redis.Redis:
    """Get or create Redis client for rate limiting"""
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = await redis.from_url(
                settings.REDIS_URL,
                decode_responses=True
            )
        except Exception as e:
            logger.warning("redis_connection_failed", error=str(e))
            _redis_client = None
    return _redis_client


class RateLimitMiddleware:
    """Rate limiting middleware using Redis for distributed rate limiting"""
    
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
    
    async def __call__(self, request: Request, call_next):
        # Get client identifier (IP address or user ID)
        client_id = request.client.host if request.client else "unknown"
        
        # Try to use Redis for rate limiting, fallback to in-memory if unavailable
        redis_client = await get_redis_client()
        now = datetime.utcnow()
        reset_time = now + timedelta(minutes=1)
        
        if redis_client:
            # Use Redis sliding window log algorithm
            key = f"ratelimit:{client_id}"
            pipe = redis_client.pipeline()
            current_time = now.timestamp()
            minute_ago = (now - timedelta(minutes=1)).timestamp()
            
            # Remove old entries and count current requests
            pipe.zremrangebyscore(key, 0, minute_ago)
            pipe.zcard(key)
            pipe.zadd(key, {str(current_time): current_time})
            pipe.expire(key, 60)
            results = await pipe.execute()
            request_count = results[1] + 1  # +1 for current request
            
            if request_count > self.requests_per_minute:
                logger.warning("rate_limit_exceeded", client_id=client_id)
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "detail": "Rate limit exceeded. Please try again later.",
                        "retry_after": 60
                    },
                    headers={"Retry-After": "60"}
                )
            
            remaining = max(0, self.requests_per_minute - request_count)
        else:
            # Fallback to in-memory rate limiting (for development/single instance)
            from collections import defaultdict
            if not hasattr(self, '_memory_store'):
                self._memory_store: Dict[str, list] = defaultdict(list)
            
            minute_ago = now - timedelta(minutes=1)
            self._memory_store[client_id] = [
                ts for ts in self._memory_store[client_id] if ts > minute_ago
            ]
            
            if len(self._memory_store[client_id]) >= self.requests_per_minute:
                logger.warning("rate_limit_exceeded", client_id=client_id)
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "detail": "Rate limit exceeded. Please try again later.",
                        "retry_after": 60
                    },
                    headers={"Retry-After": "60"}
                )
            
            self._memory_store[client_id].append(now)
            remaining = self.requests_per_minute - len(self._memory_store[client_id])
        
        # Continue with request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(reset_time.timestamp()))
        
        return response


class LoggingMiddleware:
    """Request logging middleware"""
    
    async def __call__(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(
            "request_started",
            method=request.method,
            path=request.url.path,
            client=request.client.host if request.client else "unknown"
        )
        
        # Process request
        try:
            response = await call_next(request)
            duration = time.time() - start_time
            
            # Log response
            logger.info(
                "request_completed",
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration_ms=duration * 1000
            )
            
            # Update metrics
            api_requests.labels(
                method=request.method,
                endpoint=request.url.path,
                status=response.status_code
            ).inc()
            
            api_request_duration.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                "request_failed",
                method=request.method,
                path=request.url.path,
                error=str(e),
                duration_ms=duration * 1000
            )
            raise


class ErrorHandlingMiddleware:
    """Global error handling middleware"""
    
    async def __call__(self, request: Request, call_next):
        try:
            return await call_next(request)
        except HTTPException:
            # Let FastAPI handle HTTP exceptions
            raise
        except Exception as e:
            logger.error(
                "unhandled_exception",
                path=request.url.path,
                error=str(e),
                error_type=type(e).__name__
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "detail": "An internal server error occurred",
                    "error_type": type(e).__name__
                }
            )

