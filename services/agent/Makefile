.PHONY: build start-agent shell-agent stop-agent clean

APP_NAME = fleethub-agent
IMAGE_NAME = fleethub/agent:latest
CONTAINER_NAME = fleethub-agent-dev

build:
	@echo "Building Docker image..."
	docker build -t $(IMAGE_NAME) .

start-agent: build
	@echo "Starting agent container..."
	docker rm -f $(CONTAINER_NAME) 2>/dev/null || true
	docker run -d \
		--network host\
		--name $(CONTAINER_NAME) \
		-it \
		$(IMAGE_NAME) \
		sleep infinity

shell-agent: start-agent
	@echo "Entering agent container..."
	docker exec -it $(CONTAINER_NAME) /bin/sh

stop-agent:
	@echo "Stopping agent container..."
	docker stop $(CONTAINER_NAME) || true
	docker rm $(CONTAINER_NAME) || true

clean:
	@echo "Removing image..."
	docker rmi $(IMAGE_NAME) || true
