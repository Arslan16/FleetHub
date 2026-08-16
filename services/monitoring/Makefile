.PHONY: tests test-db clean-db

POSTGRES_CONTAINER = monitoring_test_db
POSTGRES_IMAGE = timescale/timescaledb:2.28.3-pg17

DB_HOST = localhost
DB_PORT = 5535
DB_NAME = monitoring_test_db
DB_USER = postgres
DB_PASSWORD = postgres


tests: test-db test-rabbitmq
	@echo "Запускаем unit-тесты monitoring..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	PYTHONPATH=. \
	pytest -v -s --cov=. --cov-report=term-missing ./tests

test-db:
	@echo "Поднимаем тестовую Postgres для monitoring..."
	-docker rm -f $(POSTGRES_CONTAINER) || true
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

test-rabbitmq:
	@echo "Поднимаем тестовый RabbitMQ для agent-gateway..."
	-docker rm -f $(RABBITMQ_CONTAINER) || true
	docker run -d --name $(RABBITMQ_CONTAINER) -p $(RABBITMQ_PORT):5672 $(RABBITMQ_IMAGE)

migration: test-db
	@test -n "$(m)" || (echo "Ошибка: укажи m=\"...\"" && exit 1)
	@echo "Накатываем существующие миграции..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
		uv run --active alembic upgrade head
	@echo "Генерируем миграцию: $(m)"
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
		uv run --active alembic revision --autogenerate -m "$(m)"

	-docker rm -f $(POSTGRES_CONTAINER) || true
