"""
Pytest configuration and shared fixtures
"""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from main import app


@pytest.fixture
def client():
    """Test client for synchronous requests"""
    return TestClient(app)


@pytest.fixture
async def async_client():
    """Async test client for asynchronous requests"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_user():
    """Mock user data for testing"""
    return {
        "user_id": "test-user-123",
        "email": "test@example.com",
        "name": "Test User"
    }


@pytest.fixture
def mock_auth_token():
    """Mock authentication token (in real tests, generate valid JWT)"""
    return "mock-bearer-token"

