.PHONY: build start clean tidy fmt

APP_NAME = agent
IMAGE_NAME = fleethub/agent:latest

build:
	@echo "Building $(APP_NAME)..."
	go build -o $(APP_NAME) .

start:
	@echo "Starting $(APP_NAME)..."
	go run .

tidy:
	@echo "Tidying dependencies..."
	go mod tidy

fmt:
	@echo "Formatting code..."
	go fmt ./...

docker-build:
	@echo "Building Docker image..."
	docker build -t $(IMAGE_NAME) .

docker-run: docker-build
	@echo "Starting Docker container..."
	docker run --rm \
		--name fleethub-agent \
		-e FLEET_API_URL="$(FLEET_API_URL)" \
		$(IMAGE_NAME)