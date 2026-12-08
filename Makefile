.PHONY: install frontend-install frontend-dev frontend-build backend-dev docker-up docker-down

install:
	python -m pip install -e .

frontend-install:
	npm --prefix frontend install

frontend-dev:
	npm --prefix frontend run dev

frontend-build:
	npm --prefix frontend run build

backend-dev:
	uvicorn ai_business_automation.main:app --reload --app-dir src

docker-up:
	docker compose up --build

docker-down:
	docker compose down
