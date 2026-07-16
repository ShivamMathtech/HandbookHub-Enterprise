.PHONY: up down logs backend-test frontend-check seed reset

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

backend-test:
	docker compose run --rm backend pytest -q

frontend-check:
	docker compose run --rm frontend npm run check

seed:
	docker compose exec backend python -m app.seed

reset:
	docker compose down -v
	docker compose up --build
