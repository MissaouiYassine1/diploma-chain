.PHONY: up down logs ps build test test-backend test-frontend test-contracts integration lint clean

# Stack Docker (recommandé). Sous Windows sans make : utilisez directement les commandes docker compose.
up:
	docker compose down
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

ps:
	docker compose ps

build:
	docker compose build

# Tests unitaires backend dans l'image de test (sans réseau)
test-backend:
	docker compose build backend-test
	docker compose --profile test run --rm --no-deps backend-test

# Tests d'intégration contre la stack en cours d'exécution (make up d'abord)
integration:
	docker compose --profile test run --rm --no-deps backend-test pytest -m integration

# Tests locaux (sans Docker) : nécessite Node.js 22 et Python 3.12
test-contracts:
	cd contracts && npx hardhat test

test-frontend:
	cd frontend && npm test

test-backend-local:
	cd backend && pytest -m "not integration"

test: test-contracts test-backend-local test-frontend

lint:
	cd backend && ruff check .
	cd frontend && npm run lint

clean:
	docker compose down -v
