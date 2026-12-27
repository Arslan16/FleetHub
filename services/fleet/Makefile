.PHONY: tests test-db clean-db

POSTGRES_CONTAINER = fleet_test_database
POSTGRES_IMAGE = postgres:17

DB_HOST = localhost
DB_PORT = 5533
DB_NAME = fleet_test_database
DB_USER = postgres
DB_PASSWORD = postgres

AUTHORIZE_SERVICE_URL = http://authorize:8201
AGENT_GATEWAY_SERVICE_URL = http://agent-gateway:8301
AGENT_GATEWAY_SHARED_SECRET = test_shared_secret


tests: stop-containers test-db
	@echo "Запускаем unit-тесты fleet..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	AGENT_GATEWAY_SERVICE_URL=$(AGENT_GATEWAY_SERVICE_URL) \
	AGENT_GATEWAY_SHARED_SECRET=$(AGENT_GATEWAY_SHARED_SECRET) \
	PYTHONPATH=. \
	pytest -v -s --cov=. --cov-report=term-missing --cov-fail-under=90 ./tests
	$(MAKE) stop-containers

test-db:
	@echo "Поднимаем тестовую Postgres для fleet..."
	docker run -d --name $(POSTGRES_CONTAINER) -p $(DB_PORT):5432 \
		-e POSTGRES_DB=$(DB_NAME) \
		-e POSTGRES_USER=$(DB_USER) \
		-e POSTGRES_PASSWORD=$(DB_PASSWORD) \
		$(POSTGRES_IMAGE)

	@echo "Ждем пока база стартует..."
	@sleep 1 && \
	until docker exec $(POSTGRES_CONTAINER) pg_isready -U $(DB_USER); do \
		echo "Ждем PostgreSQL..."; \
		sleep 1; \
	done

migration: stop-containers test-db
	@test -n "$(m)" || (echo "Ошибка: укажи m=\"...\"" && exit 1)
	@echo "Накатываем существующие миграции..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	AGENT_GATEWAY_SERVICE_URL=$(AGENT_GATEWAY_SERVICE_URL) \
	AGENT_GATEWAY_SHARED_SECRET=$(AGENT_GATEWAY_SHARED_SECRET) \
		uv run --active alembic upgrade head
	@echo "Генерируем миграцию: $(m)"
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	AGENT_GATEWAY_SERVICE_URL=$(AGENT_GATEWAY_SERVICE_URL) \
	AGENT_GATEWAY_SHARED_SECRET=$(AGENT_GATEWAY_SHARED_SECRET) \
		uv run --active alembic revision --autogenerate -m "$(m)"

	-docker rm -f $(POSTGRES_CONTAINER) || true
	$(MAKE) stop-containers

stop-containers:
	-@docker rm -f $(POSTGRES_CONTAINER) || true
