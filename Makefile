.PHONY: all up down test lint build migrate

up:
	docker compose up --build

down:
	docker compose down

test:
	docker compose exec backend pytest -m "not integration"

lint:
	docker compose exec frontend npm run lint

build:
	docker compose build

migrate:
	@echo "Available targets:"
	@echo "  make up        - Start all services"
	@echo "  make down    - Stop all services"
	@echo "  make test    - Run backend tests"
	@echo "  make lint    - Run frontend lint"
	@echo "  make build   - Build all Docker images"