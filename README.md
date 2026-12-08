# Energy Siting Optimizer

A transparent scoring engine that evaluates renewable energy sites in seconds.

Instead of a black-box model, every point in the 0–100 score is traceable to real inputs — solar irradiance, wind speed, land cost, and grid distance. Built as a full-stack portfolio project with FastAPI + React.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DECISIONS.md](docs/DECISIONS.md) for design choices.

## Demo

### Strong Candidate (89.2)
![Strong score](docs/screenshots/02-strong-score.png)

### Moderate Candidate
![Moderate score](docs/screenshots/01-moderate.png)

### Weak Candidate
![Weak score](docs/screenshots/03-weak-score.png)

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