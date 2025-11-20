#!/usr/bin/env python3
"""
Health check script for AgentForge services
"""

import sys
import requests
import subprocess
from typing import Dict, Tuple


def check_service(name: str, url: str, timeout: int = 5) -> Tuple[bool, str]:
    """Check if a service is healthy"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return True, "healthy"
        else:
            return False, f"unhealthy (status: {response.status_code})"
    except requests.exceptions.RequestException as e:
        return False, f"unreachable: {str(e)}"


def check_database() -> Tuple[bool, str]:
    """Check database connection"""
    try:
        result = subprocess.run(
            ["pg_isready", "-h", "localhost", "-p", "5432", "-U", "agentforge"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0:
            return True, "connected"
        else:
            return False, "not ready"
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        return False, f"error: {str(e)}"


def check_redis() -> Tuple[bool, str]:
    """Check Redis connection"""
    try:
        result = subprocess.run(
            ["redis-cli", "ping"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0 and b"PONG" in result.stdout:
            return True, "connected"
        else:
            return False, "not responding"
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        return False, f"error: {str(e)}"


def main():
    """Run health checks"""
    print("🔍 AgentForge Health Check\n")
    
    services = {
        "Backend API": "http://localhost:8000/health",
        "Frontend": "http://localhost:3000",
    }
    
    all_healthy = True
    
    # Check HTTP services
    for name, url in services.items():
        healthy, status = check_service(name, url)
        status_icon = "✅" if healthy else "❌"
        print(f"{status_icon} {name}: {status}")
        if not healthy:
            all_healthy = False
    
    print()
    
    # Check database
    db_healthy, db_status = check_database()
    status_icon = "✅" if db_healthy else "❌"
    print(f"{status_icon} Database: {db_status}")
    if not db_healthy:
        all_healthy = False
    
    # Check Redis
    redis_healthy, redis_status = check_redis()
    status_icon = "✅" if redis_healthy else "❌"
    print(f"{status_icon} Redis: {redis_status}")
    if not redis_healthy:
        all_healthy = False
    
    print()
    
    if all_healthy:
        print("✅ All services are healthy!")
        sys.exit(0)
    else:
        print("❌ Some services are unhealthy")
        sys.exit(1)


if __name__ == "__main__":
    main()

