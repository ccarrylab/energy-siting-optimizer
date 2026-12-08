from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class ResourceType(str, Enum):
    SOLAR = "solar"
    WIND = "wind"
    HYBRID = "hybrid"

class Location(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    name: Optional[str] = None

class ResourceData(BaseModel):
    solar_irradiance: float = Field(..., description="kWh/m²/day", ge=0)
    wind_speed: float = Field(..., description="m/s at hub height", ge=0)
    land_cost_per_acre: float = Field(..., ge=0)
    grid_distance_km: float = Field(..., ge=0)
    elevation_m: Optional[float] = Field(
        default=None, description="Accepted for future use; not part of the current score."
    )

class SitingRequest(BaseModel):
    location: Location
    resource: ResourceData
    project_type: ResourceType = ResourceType.SOLAR
    capacity_mw: float = Field(
        default=50.0, gt=0, description="Accepted for future use; not part of the current score."
    )

class SitingScore(BaseModel):
    overall_score: float = Field(..., ge=0, le=100)
    resource_score: float
    cost_score: float
    grid_score: float
    recommendation: str
    notes: list[str] = []
