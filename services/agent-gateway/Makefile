.PHONY: tests test-db stop-containers migration

POSTGRES_CONTAINER = agent-gateway_test_database
POSTGRES_IMAGE = postgres:17

DB_HOST = localhost
DB_PORT = 5534
DB_NAME = agent-gateway_test_database
DB_USER = postgres
DB_PASSWORD = postgres

REDIS_CONTAINER = agent-gateway_test_redis
REDIS_IMAGE = redis:8-alpine
REDIS_HOST = localhost
REDIS_PORT = 6380

RABBITMQ_CONTAINER = agent-gateway_test_rabbitmq
RABBITMQ_IMAGE = rabbitmq:4-management
RABBITMQ_HOST = localhost
RABBITMQ_PORT = 5673
RABBITMQ_WEB_PORT = 15673
RABBITMQ_USER = guest
RABBITMQ_PASSWORD = guest
RABBITMQ_METRICS_QUEUE = test_queue

AUTHORIZE_SERVICE_URL = http://authorize:8201
FLEET_SERVICE_URL = http://fleet:8101
FLEET_SHARED_SECRET = test_shared_secret


tests: stop-containers test-db test-redis test-rabbitmq
	@echo "Запускаем unit-тесты fleet..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	FLEET_SERVICE_URL=$(FLEET_SERVICE_URL) \
	FLEET_SHARED_SECRET=$(FLEET_SHARED_SECRET) \
	REDIS_PORT=$(REDIS_PORT) \
	REDIS_HOST=$(REDIS_HOST) \
	RABBITMQ_PORT=$(RABBITMQ_PORT) \
	RABBITMQ_USER=$(RABBITMQ_USER) \
	RABBITMQ_PASSWORD=$(RABBITMQ_PASSWORD) \
	RABBITMQ_METRICS_QUEUE=$(RABBITMQ_METRICS_QUEUE) \
	PYTHONPATH=. \
	pytest -vv -s --cov=. --cov-report=term-missing --cov-fail-under=90 ./tests --tb=short 2>&1
	$(MAKE) stop-containers

test-db:
	@echo "Поднимаем тестовую Postgres для agent-gateway..."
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

test-redis:
	@echo "Поднимаем тестовый Redis для agent-gateway..."
	docker run -d --name $(REDIS_CONTAINER) -p $(REDIS_PORT):6379 $(REDIS_IMAGE)
	until docker exec $(REDIS_CONTAINER) redis-cli ping | grep -q PONG; do \
		echo "Ждем Redis..."; \
		sleep 1; \
	done

test-rabbitmq:
	@echo "Поднимаем тестовый RabbitMQ для agent-gateway..."
	docker run -d --name $(RABBITMQ_CONTAINER) -p $(RABBITMQ_PORT):5672 $(RABBITMQ_IMAGE)

migration: stop-containers test-db
	@test -n "$(m)" || (echo "Ошибка: укажи m=\"...\"" && exit 1)
	@echo "Накатываем существующие миграции..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	FLEET_SERVICE_URL=$(FLEET_SERVICE_URL) \
	FLEET_SHARED_SECRET=$(FLEET_SHARED_SECRET) \
	REDIS_HOST=$(REDIS_HOST) \
	REDIS_PORT=$(REDIS_PORT) \
	RABBITMQ_PORT=$(RABBITMQ_PORT) \
	RABBITMQ_USER=$(RABBITMQ_USER) \
	RABBITMQ_PASSWORD=$(RABBITMQ_PASSWORD) \
	RABBITMQ_METRICS_QUEUE=$(RABBITMQ_METRICS_QUEUE) \
		uv run --active alembic upgrade head
	@echo "Генерируем миграцию: $(m)"
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	FLEET_SERVICE_URL=$(FLEET_SERVICE_URL) \
	FLEET_SHARED_SECRET=$(FLEET_SHARED_SECRET) \
	REDIS_HOST=$(REDIS_HOST) \
	REDIS_PORT=$(REDIS_PORT) \
	RABBITMQ_PORT=$(RABBITMQ_PORT) \
	RABBITMQ_USER=$(RABBITMQ_USER) \
	RABBITMQ_PASSWORD=$(RABBITMQ_PASSWORD) \
	RABBITMQ_METRICS_QUEUE=$(RABBITMQ_METRICS_QUEUE) \
		uv run --active alembic revision --autogenerate -m "$(m)"
	$(MAKE) stop-containers

stop-containers:
	-@docker rm -f $(POSTGRES_CONTAINER) || true
	-@docker rm -f $(RABBITMQ_CONTAINER) || true
	-@docker rm -f $(REDIS_CONTAINER) || true
