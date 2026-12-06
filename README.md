## Demo

| Moderate | Strong Score |
|----------|--------------|
| ![Moderate](docs/screenshots/01-moderate.png) | ![Strong](docs/screenshots/02-strong-score.png) |

| Weak Score (with notes) |
|-------------------------|
| ![Weak](docs/screenshots/03-weak-score.png) |

# Energy Siting Optimizer

Full-stack prototype that scores candidate sites for renewable energy projects.

Provide location and resource inputs (solar irradiance, wind speed, land cost, grid distance). The API returns a transparent 0–100 score with component breakdown and a plain-language recommendation.

This is a portfolio project. The scoring model is intentionally simple and deterministic so every point can be traced to an input. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DECISIONS.md](docs/DECISIONS.md) for design choices.

## Features

- Scores sites out of 100 across resource quality, land cost, and grid proximity
- Supports solar, wind, and hybrid project types
- Returns constraint notes (low irradiance, high land cost, long interconnection, etc.)
- Interactive OpenAPI docs at /docs

## Tech Stack

| Layer        | Stack                          |
|--------------|--------------------------------|
| Backend      | Python 3.12, FastAPI, Pydantic |
| Frontend     | React, TypeScript, Vite        |
| Tests        | pytest                         |
| Containers   | Docker, Docker Compose         |
| CI           | GitHub Actions                 |

## Quick Start

### Prerequisites

- Python 3.12
- Node.js 20+
- Docker (optional)

### Docker (API only)

    docker compose up --build

API available at http://localhost:8000

### Local development

**Backend**

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000

**Frontend**

    cd frontend
    npm install
    npm run dev

Frontend defaults to http://localhost:8000. Override with frontend/.env.local:

    VITE_API_URL=https://your-api.example.com

CORS is controlled by the CORS_ORIGINS environment variable (comma-separated). Default: http://localhost:5173.

## API

| Method | Path                     | Description              |
|--------|--------------------------|--------------------------|
| GET    | /health                  | Health check             |
| POST   | /api/v1/siting/score     | Score a candidate site   |

Swagger UI: http://localhost:8000/docs

### Example

    curl -X POST http://localhost:8000/api/v1/siting/score \
      -H "Content-Type: application/json" \
      -d '{
        "location": {
          "latitude": 33.45,
          "longitude": -112.07,
          "name": "Phoenix Area"
        },
        "resource": {
          "solar_irradiance": 6.2,
          "wind_speed": 3.5,
          "land_cost_per_acre": 4500,
          "grid_distance_km": 8.0
        },
        "project_type": "solar",
        "capacity_mw": 100
      }'

Example response:

    {
      "overall_score": 89.2,
      "resource_score": 40.0,
      "cost_score": 21.0,
      "grid_score": 28.2,
      "recommendation": "Strong candidate — proceed to detailed feasibility",
      "notes": []
    }

## Scoring Model

| Component | Max | Logic |
|-----------|-----|-------|
| Resource  | 40  | Solar scaled to 6 kWh/m²/day; wind to 9 m/s; hybrid splits 20/20 |
| Cost      | 30  | -2 points per $1,000/acre; 0 at $15,000/acre |
| Grid      | 30  | -0.6 points per km; 0 at 50 km |

Recommendation thresholds:

- **≥ 75** — Strong candidate, proceed to detailed feasibility
- **55–74.9** — Moderate potential, further analysis recommended
- **< 55** — Low priority, significant constraints present

## Testing

    cd backend
    pip install -r requirements-dev.txt
    pytest app/tests/ -v

Frontend:

    cd frontend
    npm run lint
    npm run build

CI runs backend tests, frontend lint + build, and Docker image build on every push/PR to main or master.

## Project Structure

    energy-siting-optimizer/
    ├── .github/workflows/ci.yml
    ├── backend/
    │   ├── app/
    │   │   ├── models/siting.py
    │   │   ├── services/optimizer.py
    │   │   ├── tests/
    │   │   └── main.py
    │   ├── Dockerfile
    │   ├── requirements.txt
    │   └── requirements-dev.txt
    ├── docs/
    │   ├── ARCHITECTURE.md
    │   └── DECISIONS.md
    ├── frontend/
    │   ├── src/
    │   └── package.json
    ├── docker-compose.yml
    └── .gitignore

## Roadmap

- Live solar/wind data from NREL or Open-Meteo
- GIS constraints (slope, protected land)
- Multi-site comparison
- Simple LCOE estimate
- Deploy to AWS (App Runner or ECS)
