.PHONY: help setup build up down logs clean test format lint health dev-setup migrate

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Setup development environment
	@./scripts/setup.sh

dev-setup: ## Setup development environment (Python script)
	@python3 scripts/dev_utils.py setup

build: ## Build Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d
	@echo "Services started. Frontend: http://localhost:3000, Backend: http://localhost:8000"

down: ## Stop all services
	docker-compose down

logs: ## View logs
	docker-compose logs -f

clean: ## Clean up containers and volumes
	docker-compose down -v
	docker system prune -f

test: ## Run tests
	cd backend && python -m pytest

test-cov: ## Run tests with coverage
	cd backend && python -m pytest --cov=. --cov-report=html --cov-report=term

format: ## Format code
	@python3 scripts/dev_utils.py format

lint: ## Lint code
	@python3 scripts/dev_utils.py lint

health: ## Check health of all services
	@python3 scripts/check_health.py

migrate: ## Apply database migrations
	@python3 scripts/dev_utils.py db migrate

migration: ## Create a new database migration (usage: make migration MESSAGE="migration message")
	@python3 scripts/dev_utils.py db create-migration "$(MESSAGE)"

deploy: ## Deploy to production
	@./scripts/deploy.sh

