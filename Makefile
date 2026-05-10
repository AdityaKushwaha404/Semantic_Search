.PHONY: install-backend install-frontend start-backend start-frontend dev

install-backend:
	. .venv/bin/activate && pip install -r backend/requirements.txt

install-frontend:
	cd web && npm install

start-backend:
	. .venv/bin/activate && uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000

start-frontend:
	cd web && npm run dev

dev:
	. .venv/bin/activate && uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000 & \
	cd web && npm run dev
