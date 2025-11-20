#!/bin/bash
# Test runner script for AgentForge

set -e

echo "🧪 Running AgentForge Test Suite"
echo "================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Change to backend directory
cd "$(dirname "$0")/../backend" || exit 1

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo -e "${RED}Error: pytest is not installed${NC}"
    echo "Install it with: pip install -r requirements.txt"
    exit 1
fi

# Run tests based on arguments
if [ "$1" == "--coverage" ] || [ "$1" == "-c" ]; then
    echo -e "${YELLOW}Running tests with coverage...${NC}"
    pytest --cov=. --cov-report=html --cov-report=term-missing --cov-report=xml
    echo ""
    echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
elif [ "$1" == "--fast" ] || [ "$1" == "-f" ]; then
    echo -e "${YELLOW}Running fast tests (no coverage)...${NC}"
    pytest -v --tb=short
elif [ "$1" == "--integration" ] || [ "$1" == "-i" ]; then
    echo -e "${YELLOW}Running integration tests only...${NC}"
    pytest tests/test_integrations.py -v
elif [ "$1" == "--unit" ] || [ "$1" == "-u" ]; then
    echo -e "${YELLOW}Running unit tests only...${NC}"
    pytest tests/test_agents.py tests/test_workflows.py tests/test_core.py -v
else
    echo -e "${YELLOW}Running all tests...${NC}"
    pytest -v
fi

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ All tests passed!${NC}"
    exit 0
else
    echo ""
    echo -e "${RED}❌ Some tests failed${NC}"
    exit 1
fi

