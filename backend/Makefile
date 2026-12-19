
.PHONY: all clean check-fastapi install-hooks

all: .env clean install-hooks
	docker compose up -d
	sleep 3
	uv sync
	uv run start-db
	uv run fastapi dev src/ft_transcendence/app/main.py --port 9000

test:
	uv run pytest -v --tb=no --show-capture=no --disable-warnings || exit 0

check-fastapi:
	uv run --frozen python -m compileall -q src/ft_transcendence
	uv run --frozen python -c "from ft_transcendence.app.main import app"

install-hooks:
	git config core.hooksPath .githooks

test-%:
	uv run pytest src/ft_transcendence/tests/api/test_$*.py -s
	
.env : .env.example
	cp .env.example .env
clean :
	docker compose down

