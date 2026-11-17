IMAGE_NAME = react-app
CONTAINER_NAME = my-node-container
APP_PATH = $(HOME)/ft_transcendence/my-app/

.PHONY: all build run clean fclean re

all: run

build:
	@if [ -z "$$(docker images -q $(IMAGE_NAME) 2> /dev/null)" ]; then \
		echo "🚀 Image '$(IMAGE_NAME)' not found. Building it now..."; \
		cd $(APP_PATH) && docker build -t $(IMAGE_NAME) .; \
	else \
		echo "✅ Image '$(IMAGE_NAME)' already exists. Skipping build phase."; \
	fi

run: build
	@if [ "$$(docker ps -aq -f name=$(CONTAINER_NAME))" ]; then \
		echo "🧹 Cleaning up old container..."; \
		docker rm -f $(CONTAINER_NAME); \
	fi
	@echo "🌐 Starting your React application..."
	docker run -d \
		-p 3000:5173 \
		--name $(CONTAINER_NAME) \
		-v "$(APP_PATH):/app" \
		-v /app/node_modules \
		$(IMAGE_NAME)

clean:
	@if [ "$$(docker ps -aq -f name=$(CONTAINER_NAME))" ]; then \
		echo "🧹 Stopping and removing container..."; \
		docker rm -f $(CONTAINER_NAME); \
	fi

fclean: clean
	@if [ "$$(docker images -q $(IMAGE_NAME) 2> /dev/null)" ]; then \
		echo "🗑️ Removing Docker image..."; \
		docker rmi -f $(IMAGE_NAME); \
	fi

re: fclean all