"""
Tests for agent API endpoints
"""

import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_root_endpoint(client):
    """Test root health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "AgentForge"


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_agent_requires_auth():
    """Test that creating an agent requires authentication"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/agents", json={
            "name": "Test Agent",
            "description": "Test"
        })
        assert response.status_code == 403  # Forbidden without auth


def test_api_docs_available(client):
    """Test that API documentation is available"""
    response = client.get("/api/docs")
    assert response.status_code == 200

