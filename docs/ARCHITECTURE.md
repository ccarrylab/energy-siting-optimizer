# Architecture

## Layers

1. **API** (`app/main.py`) — HTTP interface, validation, CORS
2. **Models** (`app/models/`) — Pydantic request/response contracts
3. **Services** (`app/services/`) — Pure scoring logic (no HTTP awareness)
4. **Tests** — Unit tests against the service layer + API contract tests

## Why FastAPI

- Automatic OpenAPI docs
- Native Pydantic validation
- Easy to extend with async external data sources later

## Scoring Design

The score is intentionally simple and deterministic:

- Resource quality (0–40)
- Land cost attractiveness (0–30)
- Grid proximity (0–30)

Every point can be traced to an input. In a production system these inputs would come from NREL, GIS layers, and transmission data.

## Trade-offs

| Decision              | Rationale                              |
|-----------------------|----------------------------------------|
| No auth               | Prototype scope                        |
| No database           | Stateless scoring is sufficient        |
| Deterministic scoring | Explainability over ML                 |
| Frontend → API direct | Keeps the prototype simple             |

## Future Extensions

- Real resource data (NREL / Open-Meteo)
- GIS constraints
- Multi-site comparison
- LCOE estimate
- AWS deployment (App Runner or ECS)
