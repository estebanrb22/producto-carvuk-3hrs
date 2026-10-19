COMPOSE := docker compose

.PHONY: build up down clean logs ps migrate migration seed test test-backend test-frontend lint build-frontend validate

build:
	$(COMPOSE) build

up:
	$(COMPOSE) up --no-build

down:
	$(COMPOSE) down

clean:
	$(COMPOSE) down --volumes --remove-orphans

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

migrate:
	$(COMPOSE) exec backend alembic upgrade head

migration:
	$(COMPOSE) exec backend alembic revision --autogenerate -m "$(name)"

seed:
	$(COMPOSE) exec backend python -m app.seed

test: test-backend test-frontend

test-backend:
	$(COMPOSE) exec backend pytest -p no:cacheprovider

test-frontend:
	$(COMPOSE) exec frontend npm test

lint:
	$(COMPOSE) exec backend ruff check --no-cache .
	$(COMPOSE) exec frontend npm run lint

build-frontend:
	$(COMPOSE) exec frontend npm run build

validate: test lint build-frontend
	$(COMPOSE) exec backend alembic check
