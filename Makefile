.PHONY: setup lint format test run-backend run-frontend

setup:
	@echo "Setting up backend dependencies..."
	cd backend && python -m venv venv && .\venv\Scripts\Activate.ps1 && pip install -r requirements.txt
	@echo "Setting up frontend dependencies..."
	cd frontend && npm install

lint:
	@echo "Running backend linters..."
	cd backend && ruff check .
	@echo "Running frontend linters..."
	cd frontend && npm run lint

format:
	@echo "Formatting backend code..."
	cd backend && ruff check . --fix && black . && isort .

test:
	@echo "Running backend tests..."
	cd backend && pytest --cov=app tests/

run-backend:
	@echo "Starting backend..."
	cd backend && uvicorn main:app --reload

run-frontend:
	@echo "Starting frontend..."
	cd frontend && npm run dev
