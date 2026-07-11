.PHONY: start start-daemon stop ruff-check


start:
	docker compose up --build

start-daemon:
	docker compose up --build -d

stop:
	docker compose down

ruff-check:
	uv run ruff check
