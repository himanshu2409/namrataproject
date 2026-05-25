PYTHON = C:\Users\hyadav\AppData\Local\Programs\Python\Python312\python.exe
STREAMLIT = C:\Users\hyadav\AppData\Local\Programs\Python\Python312\Scripts\streamlit.exe

.PHONY: install run test lint docker-build docker-up clean

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(STREAMLIT) run app.py

test:
	$(PYTHON) -m pytest tests/ -v

lint:
	$(PYTHON) -m flake8 . --max-line-length=120 --exclude=venv,.venv,__pycache__

import-deployments:
	$(PYTHON) import_excel.py --file devops_deployments.xlsx --type deployments --clear

docker-build:
	docker build -t devops-tracker .

docker-up:
	docker-compose up --build

clean:
	del /Q data.db 2>nul || true
