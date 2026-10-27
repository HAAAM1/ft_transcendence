
all:
	docker compose up -d
	sleep 3
	uv run start-db
