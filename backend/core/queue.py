"""
Background task queue using Celery
"""

from celery import Celery
from core.config import settings
import structlog

logger = structlog.get_logger()

# Create Celery app
celery_app = Celery(
    "agentforge",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
)


@celery_app.task(name="agentforge.execute_agent")
def execute_agent_task(agent_id: int, input_data: dict):
    """Background task to execute an agent"""
    # This would be called asynchronously
    # Implementation would use the agent executor
    logger.info("executing_agent_task", agent_id=agent_id)
    return {"status": "completed", "agent_id": agent_id}


@celery_app.task(name="agentforge.send_notification")
def send_notification_task(notification_id: int):
    """Background task to send notification"""
    logger.info("sending_notification_task", notification_id=notification_id)
    return {"status": "sent", "notification_id": notification_id}


@celery_app.task(name="agentforge.process_webhook")
def process_webhook_task(webhook_data: dict):
    """Background task to process webhook"""
    logger.info("processing_webhook_task")
    return {"status": "processed"}

