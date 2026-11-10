
all: clean
	docker compose up -d
	sleep 3
	uv sync
	uv run start-db
	uv run fastapi dev src/ft_transcendence/main.py 
clean :
	docker compose down
