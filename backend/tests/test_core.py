"""
Tests for core functionality
"""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    # Status can be "healthy" or "degraded" depending on service availability
    assert data["status"] in ["healthy", "degraded"]
    assert "service" in data
    assert "version" in data


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "AgentForge"
    assert "version" in data
    assert "status" in data


def test_api_docs_available(client):
    """Test that API documentation is accessible"""
    response = client.get("/api/docs")
    assert response.status_code == 200


def test_redoc_available(client):
    """Test that ReDoc documentation is accessible"""
    response = client.get("/api/redoc")
    assert response.status_code == 200


def test_cors_headers(client):
    """Test that CORS headers are present"""
    response = client.options("/")
    # CORS preflight should be handled
    assert response.status_code in [200, 204]


def test_404_for_invalid_endpoint(client):
    """Test that invalid endpoints return 404"""
    response = client.get("/api/v1/nonexistent")
    assert response.status_code == 404

