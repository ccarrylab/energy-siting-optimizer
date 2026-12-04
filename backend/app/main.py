import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.siting import SitingRequest, SitingScore
from app.services.optimizer import calculate_siting_score

# Comma-separated list, e.g. "http://localhost:5173,https://siting.example.com"
DEFAULT_CORS_ORIGINS = "http://localhost:5173"
cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
    if origin.strip()
]

app = FastAPI(
    title="Energy Siting Optimizer",
    description="Prototype for renewable energy project siting and optimization",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "energy-siting-optimizer"}

@app.get("/")
def root():
    return {
        "message": "Energy Siting Optimizer API",
        "docs": "/docs",
        "health": "/health"
    }

@app.post("/api/v1/siting/score", response_model=SitingScore)
def score_site(request: SitingRequest):
    """
    Score a potential renewable energy site based on resource quality,
    land cost, and grid proximity.
    """
    return calculate_siting_score(request)
