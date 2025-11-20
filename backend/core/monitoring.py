"""
Monitoring and observability setup
"""

from prometheus_client import Counter, Histogram, Gauge, start_http_server
import structlog

from core.config import settings

logger = structlog.get_logger()

# Metrics
agent_executions = Counter(
    "agent_executions_total",
    "Total number of agent executions",
    ["agent_id", "status"]
)

agent_execution_duration = Histogram(
    "agent_execution_duration_seconds",
    "Agent execution duration in seconds",
    ["agent_id"]
)

active_agents = Gauge(
    "active_agents",
    "Number of currently active agents"
)

workflow_executions = Counter(
    "workflow_executions_total",
    "Total number of workflow executions",
    ["workflow_id", "status"]
)

api_requests = Counter(
    "api_requests_total",
    "Total API requests",
    ["method", "endpoint", "status"]
)

api_request_duration = Histogram(
    "api_request_duration_seconds",
    "API request duration in seconds",
    ["method", "endpoint"]
)


def setup_monitoring():
    """Initialize monitoring and metrics"""
    if settings.ENABLE_METRICS:
        try:
            start_http_server(settings.METRICS_PORT)
            logger.info("metrics_server_started", port=settings.METRICS_PORT)
        except Exception as e:
            logger.warning("metrics_server_failed", error=str(e))

