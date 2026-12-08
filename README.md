## Demo

| Moderate | Strong Score |
|----------|--------------|
| ![Moderate](docs/screenshots/01-moderate.png) | ![Strong](docs/screenshots/02-strong-score.png) |

| Weak Score (with notes) |
|-------------------------|
| ![Weak](docs/screenshots/03-weak-score.png) |

# Energy Siting Optimizer

A transparent scoring engine that evaluates renewable energy sites in seconds.

Instead of a black-box model, every point in the 0–100 score is traceable to real inputs — solar irradiance, wind speed, land cost, and grid distance. Built as a full-stack portfolio project with FastAPI + React.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DECISIONS.md](docs/DECISIONS.md) for design choices.

## Demo

### Strong candidate
![Strong candidate](docs/screenshots/02-strong-score.png)

### Moderate candidate
![Moderate candidate](docs/screenshots/01-moderate.png)

### Weak candidate
![Weak candidate](docs/screenshots/03-weak-score.png)

## Features

- Scores sites out of 100 across resource quality, land cost, and grid proximity
- Supports solar, wind, and hybrid project types
- Returns constraint notes (low irradiance, high land cost, long interconnection, etc.)
- Interactive OpenAPI docs at `/docs`
- Fully deterministic scoring — every point is explainable

## Why this project

Most site selection tools are either proprietary black boxes or static spreadsheets. This project keeps the scoring model intentionally simple and transparent so every recommendation can be audited. It demonstrates clean API design, full-stack integration, and clear technical decision-making.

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

```bash
docker compose up --build
```

The API is then available at http://localhost:8000/.

### Local development

**Backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at http://localhost:5173/. To point it at another API, create `frontend/.env.local`:

```text
VITE_API_URL=https://your-api.example.com
```

CORS is controlled by the `CORS_ORIGINS` environment variable (comma-separated). Default: `http://localhost:5173`.

## API

| Method | Path                    | Description           |
|--------|-------------------------|-----------------------|
| GET    | `/health`               | Health check          |
| POST   | `/api/v1/siting/score`  | Score a candidate site |

Swagger UI: http://localhost:8000/docs

### Example

```bash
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
```

Example response:

```json
{
  "overall_score": 86.2,
  "resource_score": 40.0,
  "cost_score": 21.0,
  "grid_score": 25.2,
  "recommendation": "Strong candidate — proceed to detailed feasibility",
  "notes": []
}
```

`capacity_mw` and `elevation_m` are accepted but do not affect the score yet.

## Scoring Model

| Component | Max | Logic |
|-----------|-----|-------|
| Resource  | 40  | Solar scaled to 6 kWh/m²/day; wind to 9 m/s; hybrid splits 20/20 |
| Cost      | 30  | −2 points per $1,000/acre; 0 at $15,000/acre |
| Grid      | 30  | −0.6 points per km; 0 at 50 km |

Recommendation thresholds:

- **≥ 75** — Strong candidate, proceed to detailed feasibility
- **55–74.9** — Moderate potential, further analysis recommended
- **< 55** — Low priority, significant constraints present

All thresholds and weights are named constants at the top of `backend/app/services/optimizer.py`.

## Testing

**Backend**

```bash
cd backend
pip install -r requirements-dev.txt
pytest app/tests/ -v
```

**Frontend**

```bash
cd frontend
npm run lint
npm run build
```

CI runs backend tests, frontend lint and build, and a Docker image build on every push and pull request to `main`.

## Project Structure

```text
energy-siting-optimizer/
├── .github/workflows/ci.yml
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, routes
│   │   ├── models/siting.py   # Pydantic request/response models
│   │   ├── services/optimizer.py  # Pure scoring logic (no HTTP)
│   │   └── tests/             # Scoring rules, bounds, API contract
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-dev.txt
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DECISIONS.md
│   └── screenshots/
├── frontend/
│   ├── src/                   # React app (App.tsx holds the form and results)
│   └── package.json
├── docker-compose.yml
└── .gitignore
```

## Roadmap

- Live solar/wind data from NREL or Open-Meteo
- GIS constraints (slope, protected land)
- Multi-site comparison
- Simple LCOE estimate
- Deploy to AWS (App Runner or ECS)
