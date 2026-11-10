
all: .env clean
	docker compose up -d
	sleep 3
	uv sync
	uv run start-db
	uv run fastapi dev src/ft_transcendence/main.py
.env : .env.example
	cp .env.example .env
clean :
	docker compose down
