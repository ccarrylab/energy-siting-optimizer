# Architecture

## Overview

Layered design with clear separation of concerns:

1. API Layer (app/main.py) – HTTP interface, validation, CORS
2. Domain Models (app/models/) – Pydantic models that define the contract
3. Services (app/services/) – Pure business logic (no HTTP knowledge)
4. Tests – Unit tests against the service layer

## Key Design Decisions

### Why FastAPI?
- Excellent developer experience and automatic OpenAPI docs
- Native Pydantic integration gives strong runtime validation
- Async-ready if we later need external weather/GIS services

### Scoring Approach
The scoring function is intentionally simple and transparent:
- Resource quality (0–40 points)
- Land cost attractiveness (0–30 points)
- Grid proximity (0–30 points)

This makes the system easy to explain, test, and extend. In production these inputs would come from richer data sources (NREL, GIS layers, transmission data, etc.).

### Trade-offs Made
- No authentication (prototype scope)
- No database (stateless scoring is sufficient)
- Frontend talks directly to the API
- Deterministic scoring prioritized over ML for explainability

## Future Extensions
- Real solar/wind data from NREL or Open-Meteo
- GIS constraints (slope, protected land, etc.)
- Multi-site comparison
- Simple LCOE estimate
- Deploy to AWS (App Runner or ECS)