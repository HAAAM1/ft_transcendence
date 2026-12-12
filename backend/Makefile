up:
	docker compose up -d

build:
	docker compose up -d --build

down:
	docker compose down

status:
	docker compose ps

logs:
	docker compose logs -f

clean:
	docker compose down -v

#open postgres interactive shell
db-shell:
	docker compose exec database sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'
