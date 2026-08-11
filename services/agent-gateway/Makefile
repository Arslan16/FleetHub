.PHONY: tests test-db clean-db

POSTGRES_CONTAINER = agent-gateway_test_database
POSTGRES_IMAGE = postgres:17

DB_HOST = localhost
DB_PORT = 5534
DB_NAME = agent-gateway_test_database
DB_USER = postgres
DB_PASSWORD = postgres
DATABASE_URL = postgresql+asyncpg://$(DB_USER):$(DB_PASSWORD)@$(DB_HOST):$(DB_PORT)/$(DB_NAME)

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


tests: test-db test-redis test-rabbitmq
	@echo "Запускаем unit-тесты fleet..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	REDIS_PORT=$(REDIS_PORT) \
	REDIS_HOST=$(REDIS_HOST) \
	RABBITMQ_PORT=$(RABBITMQ_PORT) \
	RABBITMQ_METRICS_QUEUE=$(RABBITMQ_METRICS_QUEUE) \
	PYTHONPATH=. \
	pytest -vv -s --cov=. --cov-report=term-missing ./tests --tb=short 2>&1


test-db:
	@echo "Поднимаем тестовую Postgres для agent-gateway..."
	-docker stop $(POSTGRES_CONTAINER) || true
	-docker rm $(POSTGRES_CONTAINER) || true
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
	-docker stop $(REDIS_CONTAINER) || true
	-docker rm $(REDIS_CONTAINER) || true
	docker run -d --name $(REDIS_CONTAINER) -p $(REDIS_PORT):6379 $(REDIS_IMAGE)
	until docker exec $(REDIS_CONTAINER) redis-cli ping | grep -q PONG; do \
		echo "Ждем Redis..."; \
		sleep 1; \
	done

test-rabbitmq:
	-docker stop $(RABBITMQ_CONTAINER) || true
	-docker rm $(RABBITMQ_CONTAINER) || true
	docker run -d --rm --name $(RABBITMQ_CONTAINER) -p $(RABBITMQ_PORT):5672 $(RABBITMQ_IMAGE)

tests-debug: test-db test-redis test-rabbitmq
	@echo "Запускаем unit-тесты fleet..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	REDIS_PORT=$(REDIS_PORT) \
	REDIS_HOST=$(REDIS_HOST) \
	RABBITMQ_PORT=$(RABBITMQ_PORT) \
	RABBITMQ_METRICS_QUEUE=$(RABBITMQ_METRICS_QUEUE) \
	PYTHONPATH=. \
	python -m debugpy --listen 5678 --wait-for-client -m pytest -v -s --cov=. --cov-report=term-missing --full-trace ./tests


migration: test-db
	@test -n "$(m)" || (echo "Ошибка: укажи m=\"...\"" && exit 1)
	@echo "Накатываем существующие миграции..."
	@DATABASE_URL="$(DATABASE_URL)" \
		uv run --active alembic upgrade head
	@echo "Генерируем миграцию: $(m)"
	@DATABASE_URL="$(DATABASE_URL)" \
		uv run --active alembic revision --autogenerate -m "$(m)"

	-docker stop $(POSTGRES_CONTAINER) || true
	-docker rm $(POSTGRES_CONTAINER) || true
