from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.siting import SitingRequest, SitingScore
from app.services.optimizer import calculate_siting_score

app = FastAPI(
    title="Energy Siting Optimizer",
    description="Prototype for renewable energy project siting and optimization",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
