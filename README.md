# Energy Siting Optimizer

A full-stack prototype for evaluating renewable energy project sites. Built as a portfolio piece demonstrating senior-level software engineering practices aligned with energy analytics roles.

## What it does

Takes location and resource data (solar irradiance, wind speed, land cost, grid proximity) and produces a transparent, explainable siting score with recommendations.

## Tech Stack

- **Backend**: Python, FastAPI, Pydantic
- **Frontend**: React + TypeScript + Vite
- **Testing**: pytest
- **Containerization**: Docker
- **CI**: GitHub Actions

## Quick Start

### Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

### Frontend
cd frontend
npm install
npm run dev

### Docker
docker compose up --build

## API

- GET /health – Health check
- POST /api/v1/siting/score – Score a potential site

Interactive docs: http://localhost:8000/docs

## Project Structure

energy-siting-optimizer/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── services/
│   │   ├── tests/
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
├── docs/
└── docker-compose.yml