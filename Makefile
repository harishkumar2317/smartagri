# SmartAgri - common developer commands.
# On Windows without GNU Make, use the PowerShell scripts in scripts/ instead.

PY ?= python
NPM ?= npm

.PHONY: setup setup-ml setup-backend setup-frontend data train-quick train eval export backend frontend test test-backend test-frontend lint docker-up docker-down clean

setup: setup-ml setup-backend setup-frontend

setup-ml:
	$(PY) -m pip install -r ml/requirements.txt

setup-backend:
	$(PY) -m pip install -r backend/requirements.txt

setup-frontend:
	cd frontend && $(NPM) install

data:
	$(PY) ml/data/prepare_dataset.py --source auto

train-quick: data
	$(PY) ml/train.py --quick
	$(PY) ml/export_model.py

train: data
	$(PY) ml/train.py
	$(PY) ml/export_model.py

eval:
	$(PY) ml/evaluate.py

export:
	$(PY) ml/export_model.py

backend:
	cd backend && $(PY) -m uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && $(NPM) run dev

test: test-backend test-frontend

test-backend:
	cd backend && $(PY) -m pytest -q

test-frontend:
	cd frontend && $(NPM) test

lint:
	cd frontend && $(NPM) run lint

docker-up:
	docker compose up --build

docker-down:
	docker compose down

clean:
	rm -rf frontend/dist frontend/coverage backend/.pytest_cache ml/outputs/evaluation
