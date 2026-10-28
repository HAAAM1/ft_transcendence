
all: clean
	docker compose up -d
	sleep 3
	uv run start-db
clean :
	docker compose down
