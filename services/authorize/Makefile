.PHONY: tests test-db clean-db

POSTGRES_CONTAINER = authorize_test_db
POSTGRES_IMAGE = postgres:17

DB_HOST = localhost
DB_PORT = 5532
DB_NAME = authorize_test_db
DB_USER = postgres
DB_PASSWORD = postgres
JWT_SECRET = test_jwt_secret


tests: stop-containers test-db
	@echo "Запускаем unit-тесты authorize..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	JWT_SECRET=$(JWT_SECRET) \
	PYTHONPATH=. \
	pytest -v -s --cov=. --cov-report=term-missing --cov-fail-under=90 ./tests
	$(MAKE) stop-containers

test-db:
	@echo "Поднимаем тестовую Postgres для authorize..."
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

migration: test-db
	@test -n "$(m)" || (echo "Ошибка: укажи m=\"...\"" && exit 1)
	@echo "Накатываем существующие миграции..."
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	JWT_SECRET=$(JWT_SECRET) \
		uv run --active alembic upgrade head
	@echo "Генерируем миграцию: $(m)"
	DB_HOST=$(DB_HOST) \
	DB_PORT=$(DB_PORT) \
	DB_NAME=$(DB_NAME) \
	DB_USER=$(DB_USER) \
	DB_PASSWORD=$(DB_PASSWORD) \
	JWT_SECRET=$(JWT_SECRET) \
		uv run --active alembic revision --autogenerate -m "$(m)"

	$(MAKE) stop-containers

stop-containers:
	-@docker rm -f $(POSTGRES_CONTAINER) || true
