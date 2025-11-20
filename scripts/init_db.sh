#!/bin/bash

# Initialize AgentForge database
# This script creates all necessary database tables

set -e

echo "🗄️  Initializing AgentForge database..."

# Check if using Docker
if command -v docker-compose &> /dev/null && docker-compose ps | grep -q backend; then
    echo "Using Docker Compose..."
    docker-compose exec backend python -c "
import asyncio
import sys
sys.path.insert(0, '/app')
from core.database import init_db
asyncio.run(init_db())
print('✅ Database initialized successfully!')
"
else
    echo "Using local Python environment..."
    cd backend
    source venv/bin/activate 2>/dev/null || true
    python -c "
import asyncio
import sys
from core.database import init_db
asyncio.run(init_db())
print('✅ Database initialized successfully!')
"
fi

echo "✅ Done!"

