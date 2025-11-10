.PHONY: dev-up dev-down backtest paper live learn lint test fmt

dev-up:
	docker compose up -d --build

dev-down:
	docker compose down -v

backtest:
	docker compose run --rm app python -m app.backtest.run

paper:
	docker compose run --rm app python -m app.exec.paper

live:
	docker compose run --rm app python -m app.exec.live --dry-run=false

learn:
	docker compose run --rm app python -m app.exec.online_learn

lint:
	ruff check . && mypy app

fmt:
	ruff format .

test:
	pytest -q
