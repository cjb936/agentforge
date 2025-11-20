"""
AgentForge - Main FastAPI Application
AI Agent Automation Platform Backend
"""

from fastapi import FastAPI, HTTPException, Depends, status, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import structlog
from typing import Optional

from api.routes import agents, workflows, integrations, auth, analytics, scheduler, templates, webhooks, organizations, apikeys, export_import, versions, advanced_analytics, realtime, notifications, marketplace, billing, collaboration, optimization, health, search, audit, backups, activity, insights, testing, usage, settings, ai_assistant, automation, experiments, oauth, monitoring, data_pipeline, ai_models, embeddings, vector_store, rag, agent_chains, streaming, batch
from core.database import init_db
from core.config import settings
from core.monitoring import setup_monitoring
from core.scheduler import AgentScheduler
from core.middleware import RateLimitMiddleware, LoggingMiddleware, ErrorHandlingMiddleware
from core.security import verify_token

logger = structlog.get_logger()

# Global scheduler instance
scheduler = AgentScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("starting_application", version=settings.VERSION)
    
    # Initialize database
    await init_db()
    logger.info("database_initialized")
    
    # Setup monitoring
    setup_monitoring()
    logger.info("monitoring_initialized")
    
    # Start scheduler
    await scheduler.start()
    logger.info("scheduler_started")
    
    yield
    
    # Stop scheduler
    await scheduler.stop()
    logger.info("scheduler_stopped")
    
    logger.info("shutting_down_application")


app = FastAPI(
    title="AgentForge API",
    description="AI Agent Automation Platform",
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Middleware (order matters - last added is first executed)
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """Validate JWT token and return user"""
    token = credentials.credentials
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"user_id": user_id, "email": payload.get("email")}


# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
app.include_router(workflows.router, prefix="/api/v1/workflows", tags=["Workflows"])
app.include_router(integrations.router, prefix="/api/v1/integrations", tags=["Integrations"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(advanced_analytics.router, prefix="/api/v1/analytics", tags=["Advanced Analytics"])
app.include_router(scheduler.router, prefix="/api/v1/scheduler", tags=["Scheduler"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["Templates"])
app.include_router(webhooks.router, prefix="/api/v1/webhooks", tags=["Webhooks"])
app.include_router(organizations.router, prefix="/api/v1/organizations", tags=["Organizations"])
app.include_router(apikeys.router, prefix="/api/v1/apikeys", tags=["API Keys"])
app.include_router(export_import.router, prefix="/api/v1", tags=["Export/Import"])
app.include_router(versions.router, prefix="/api/v1", tags=["Versions"])
app.include_router(realtime.router, prefix="/api/v1", tags=["Real-time"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["Notifications"])
app.include_router(marketplace.router, prefix="/api/v1/marketplace", tags=["Marketplace"])
app.include_router(billing.router, prefix="/api/v1/billing", tags=["Billing"])
app.include_router(collaboration.router, prefix="/api/v1/collaboration", tags=["Collaboration"])
app.include_router(optimization.router, prefix="/api/v1/optimization", tags=["Optimization"])
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(backups.router, prefix="/api/v1/backups", tags=["Backups"])
app.include_router(activity.router, prefix="/api/v1/activity", tags=["Activity"])
app.include_router(insights.router, prefix="/api/v1/insights", tags=["Insights"])
app.include_router(testing.router, prefix="/api/v1/testing", tags=["Testing"])
app.include_router(usage.router, prefix="/api/v1/usage", tags=["Usage"])
app.include_router(settings.router, prefix="/api/v1/settings", tags=["Settings"])
app.include_router(ai_assistant.router, prefix="/api/v1/ai-assistant", tags=["AI Assistant"])
app.include_router(automation.router, prefix="/api/v1/automation", tags=["Automation"])
app.include_router(experiments.router, prefix="/api/v1/experiments", tags=["Experiments"])
app.include_router(oauth.router, prefix="/api/v1/oauth", tags=["OAuth"])
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["Monitoring"])
app.include_router(data_pipeline.router, prefix="/api/v1/pipelines", tags=["Data Pipelines"])
app.include_router(ai_models.router, prefix="/api/v1/models", tags=["AI Models"])
app.include_router(embeddings.router, prefix="/api/v1/embeddings", tags=["Embeddings"])
app.include_router(vector_store.router, prefix="/api/v1/vector-stores", tags=["Vector Stores"])
app.include_router(rag.router, prefix="/api/v1/rag", tags=["RAG"])
app.include_router(agent_chains.router, prefix="/api/v1/agent-chains", tags=["Agent Chains"])
app.include_router(streaming.router, prefix="/api/v1/streaming", tags=["Streaming"])
app.include_router(vector_store.router, prefix="/api/v1/vector-store", tags=["Vector Store"])
app.include_router(batch.router, prefix="/api/v1", tags=["Batch Operations"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "AgentForge",
        "version": settings.VERSION,
        "status": "operational",
        "message": "AI Agent Automation Platform"
    }


@app.get("/health")
async def health_check():
    """Basic health check endpoint (for load balancers/monitoring)"""
    # Quick health check - returns healthy if service is running
    # For detailed checks with dependency verification, use /api/v1/health/detailed
    health_status = {
        "status": "healthy",
        "service": "AgentForge",
        "version": settings.VERSION
    }
    
    # Quick async checks without blocking
    try:
        from core.database import engine
        from sqlalchemy import text
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        health_status["database"] = "connected"
    except Exception:
        health_status["database"] = "disconnected"
        health_status["status"] = "degraded"
    
    try:
        import redis.asyncio as redis
        redis_client = await redis.from_url(settings.REDIS_URL)
        await redis_client.ping()
        await redis_client.close()
        health_status["redis"] = "connected"
    except Exception:
        health_status["redis"] = "disconnected"
        health_status["status"] = "degraded"
    
    return health_status


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )

