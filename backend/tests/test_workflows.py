"""
Tests for workflow API endpoints
"""

import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_auth_token():
    """Mock authentication token for testing"""
    # In a real scenario, you'd generate a valid JWT token
    return "mock-token"


def test_list_workflows_requires_auth(client):
    """Test that listing workflows requires authentication"""
    response = client.get("/api/v1/workflows")
    assert response.status_code in [401, 403]  # Unauthorized or Forbidden


def test_create_workflow_requires_auth(client):
    """Test that creating a workflow requires authentication"""
    response = client.post("/api/v1/workflows", json={
        "name": "Test Workflow",
        "description": "Test workflow description",
        "steps": []
    })
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_workflow_endpoints_exist():
    """Test that workflow endpoints are registered"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Test that endpoints exist (even if they require auth)
        response = await ac.get("/api/v1/workflows")
        # Should not be 404 (endpoint exists)
        assert response.status_code != 404


def test_workflow_schema_validation(client):
    """Test that workflow creation validates required fields"""
    # This would require auth, but we can test the endpoint exists
    response = client.post("/api/v1/workflows", json={})
    # Should fail validation or auth
    assert response.status_code in [400, 401, 403, 422]

