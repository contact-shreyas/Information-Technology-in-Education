DOCKER ?= docker
COMPOSE ?= docker compose

build:
	$(COMPOSE) build

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

db.migrate:
	$(COMPOSE) run --rm backend python app/db/init.py

db.reset:
	$(COMPOSE) down -v
	$(COMPOSE) up -d postgres

check:
	$(COMPOSE) run --rm backend /app/scripts/prestart.sh

frontend.test:
	cd frontend && pnpm test

backend.test:
	cd backend && pytest
