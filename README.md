# Energy Siting Optimizer

A full-stack prototype for screening candidate sites for renewable energy projects. Give it location and resource data (solar irradiance, wind speed, land cost, grid distance) and it returns a transparent, explainable siting score with a recommendation.

It is a portfolio project. The scoring model is deliberately simple and deterministic so every point can be traced back to an input. Design decisions and trade-offs are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DECISIONS.md](docs/DECISIONS.md).

## Features

- Scores a site out of 100 across three components: resource quality, land cost, and grid proximity
- Supports solar, wind, and hybrid projects
- Returns plain-language notes that flag constraints, such as low irradiance, high land cost, or a long grid interconnection
- Serves interactive API docs generated from the code

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Pydantic
- **Frontend:** React, TypeScript, Vite
- **Testing:** pytest
- **Containerization:** Docker, Docker Compose
- **CI:** GitHub Actions

## Getting Started

### Prerequisites

- Python 3.12
- Node.js 20 or later
- Docker (optional, for the containerized API)

### Run with Docker

```bash
docker compose up --build
```

The API is then available at http://localhost:8000. Compose runs only the backend; start the frontend separately as described below.

### Run locally

**Backend** (http://localhost:8000)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend** (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

The frontend calls `http://localhost:8000` by default. To point it elsewhere, create `frontend/.env.local` with `VITE_API_URL=https://your-api.example.com`.

The API accepts cross-origin requests only from the origins in `CORS_ORIGINS` (comma-separated). It defaults to `http://localhost:5173`. To allow another frontend, set it before starting the API, for example `CORS_ORIGINS=https://siting.example.com uvicorn app.main:app`, or in your shell before `docker compose up`.

## API

| Method | Path                   | Description           |
| ------ | ---------------------- | --------------------- |
| GET    | `/health`              | Health check          |
| POST   | `/api/v1/siting/score` | Score a potential site |

Interactive docs (Swagger UI): http://localhost:8000/docs

### Example request

```bash
curl -X POST http://localhost:8000/api/v1/siting/score \
  -H "Content-Type: application/json" \
  -d '{
    "location": {"latitude": 35.2, "longitude": -106.6, "name": "Site A"},
    "resource": {
      "solar_irradiance": 6.1,
      "wind_speed": 5.0,
      "land_cost_per_acre": 4000,
      "grid_distance_km": 12
    },
    "project_type": "solar",
    "capacity_mw": 50
  }'
```

### Request fields

| Field                              | Required | Notes                                                        |
| ---------------------------------- | -------- | ------------------------------------------------------------ |
| `location.latitude`                | Yes      | -90 to 90                                                    |
| `location.longitude`               | Yes      | -180 to 180                                                  |
| `location.name`                    | No       | Free-text label                                              |
| `resource.solar_irradiance`        | Yes      | kWh/m²/day                                                   |
| `resource.wind_speed`              | Yes      | m/s at hub height                                            |
| `resource.land_cost_per_acre`      | Yes      | Scoring assumes USD                                          |
| `resource.grid_distance_km`        | Yes      | Distance to grid interconnection                             |
| `resource.elevation_m`             | No       | Accepted but not yet used in scoring                         |
| `project_type`                     | No       | `solar` (default), `wind`, or `hybrid`                       |
| `capacity_mw`                      | No       | Defaults to 50; must be greater than 0. Accepted but not yet used in scoring |

### Example response

```json
{
  "overall_score": 84.8,
  "resource_score": 40.0,
  "cost_score": 22.0,
  "grid_score": 22.8,
  "recommendation": "Strong candidate — proceed to detailed feasibility",
  "notes": []
}
```

## How Scoring Works

| Component | Max points | Calculation                                                                                              |
| --------- | ---------- | -------------------------------------------------------------------------------------------------------- |
| Resource  | 40         | Solar scaled against 6 kWh/m²/day; wind against 9 m/s; hybrid splits 20 points between the two          |
| Cost      | 30         | Loses 2 points per $1,000 per acre; reaches 0 at $15,000 per acre                                        |
| Grid      | 30         | Loses 0.6 points per km of distance; reaches 0 at 50 km                                                  |

Recommendations by overall score:

- **75 and above:** Strong candidate, proceed to detailed feasibility
- **55 to 74.9:** Moderate potential, further analysis recommended
- **Below 55:** Low priority, significant constraints present

## Testing

```bash
cd backend
pip install -r requirements-dev.txt
pytest app/tests/ -v
```

Frontend checks:

```bash
cd frontend
npm run lint
npm run build
```

GitHub Actions runs the backend tests, lints and builds the frontend, and builds the API Docker image on every push and pull request to `main` or `master`.

## Project Structure

```
energy-siting-optimizer/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   │   └── siting.py          # Pydantic request/response models
│   │   ├── services/
│   │   │   └── optimizer.py       # Scoring logic (no HTTP code)
│   │   ├── tests/
│   │   │   ├── test_api.py        # HTTP endpoints and request validation
│   │   │   ├── test_optimizer.py
│   │   │   └── test_optimizer_bounds.py
│   │   ├── __init__.py
│   │   └── main.py                # FastAPI app, routes, CORS
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-dev.txt       # Adds pytest
├── docs/
│   ├── ARCHITECTURE.md
│   └── DECISIONS.md
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── .gitignore
└── docker-compose.yml
```

## Roadmap

- Pull real solar and wind data from NREL or Open-Meteo
- Add GIS constraints such as slope and protected land
- Compare multiple sites side by side
- Add a simple levelized cost of energy (LCOE) estimate
- Deploy to AWS (App Runner or ECS)
