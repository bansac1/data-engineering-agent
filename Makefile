.PHONY: help install dev test build clean docker-build docker-up docker-down

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	cd backend && pip install -e ".[dev]"
	cd frontend && npm install

dev: ## Start development servers locally (no Docker)
	@echo "Starting backend and frontend in development mode..."
	@echo "Backend will be available at http://localhost:8000"
	@echo "Frontend will be available at http://localhost:3000"
	@make -j2 dev-backend dev-frontend

dev-backend: ## Start backend development server
	cd backend && source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Start frontend development server
	cd frontend && npm run dev

test: ## Run tests
	cd backend && pytest
	cd frontend && npm test

lint: ## Run linting
	cd backend && black . && ruff . && mypy .
	cd frontend && npm run lint

build: ## Build for production
	cd backend && python -m build
	cd frontend && npm run build

clean: ## Clean build artifacts
	cd backend && rm -rf build/ dist/ *.egg-info/
	cd frontend && rm -rf dist/ node_modules/.cache/
	find . -type d -name __pycache__ -exec rm -rf {} +

docker-build: ## Build Docker images
	docker-compose build

docker-up: ## Start with Docker Compose
	docker-compose up -d

docker-down: ## Stop Docker Compose
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

setup-env: ## Copy example environment file
	cp .env.example .env
	@echo "Please edit .env file with your configuration"

demo: ## Run with demo data
	@echo "Starting demo with sample ONS data..."
	@make docker-up
	@echo "Demo available at http://localhost:3000"
	@echo "API docs at http://localhost:8000/docs"

start: ## Quick start with setup script
	./start.sh

dev-setup: ## Setup development environment
	./dev-setup.sh

health: ## Check system health
	./health-check.sh