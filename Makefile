.PHONY: start start-daemon stop ruff-check ruff-fix


start: stop
	docker compose up --build

start-daemon:
	docker compose up --build -d

stop:
	docker compose down

ruff-check:
	uv run ruff check

ruff-fix:
	uv run ruff check --fix

restart:
	docker compose up --build -d $(filter-out $@,$(MAKECMDGOALS))

%:
	@:
