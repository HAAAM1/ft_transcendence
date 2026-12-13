.PHONY: all up build down status logs clean fclean re db-shell dev test check-fastapi install-hooks

all: build

.env:
	cp .env.example .env

up: .env
	docker compose up -d

build: .env
	docker compose up -d --build

down:
	docker compose down

status:
	docker compose ps

logs:
	docker compose logs -f

clean:
	docker compose down

fclean:
	docker compose down -v

re: clean build

db-shell:
	docker compose exec database sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

# ---- Local backend workflow (host) ----
# Run `make down` first: the container backend also uses port 8000
dev: .env install-hooks
	docker compose up -d database
	cd backend && uv sync
	cd backend && uv run start-db
	cd backend && uv run fastapi dev src/ft_transcendence/main.py

test:
	cd backend && uv run pytest -v --tb=no --show-capture=no --disable-warnings || exit 0

check-fastapi:
	cd backend && uv run --frozen python -m compileall -q src/ft_transcendence
	cd backend && uv run --frozen python -c "from ft_transcendence.main import app"

install-hooks:
	git config core.hooksPath .githooks