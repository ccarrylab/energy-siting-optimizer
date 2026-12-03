import pytest
from app.models.siting import (
    Location,
    ResourceData,
    SitingRequest,
    ResourceType,
)
from app.services.optimizer import calculate_siting_score


def test_strong_solar_site():
    """High irradiance, low land cost, close to grid → should score well"""
    request = SitingRequest(
        location=Location(latitude=33.45, longitude=-112.07, name="Phoenix Area"),
        resource=ResourceData(
            solar_irradiance=6.2,
            wind_speed=3.5,
            land_cost_per_acre=4500,
            grid_distance_km=8.0,
        ),
        project_type=ResourceType.SOLAR,
        capacity_mw=100,
    )

    result = calculate_siting_score(request)

    assert result.overall_score >= 75
    assert "Strong candidate" in result.recommendation
    assert result.resource_score > 35


def test_marginal_site():
    """Low resource quality + expensive land + far from grid"""
    request = SitingRequest(
        location=Location(latitude=45.0, longitude=-93.0, name="Minnesota"),
        resource=ResourceData(
            solar_irradiance=3.8,
            wind_speed=4.2,
            land_cost_per_acre=14000,
            grid_distance_km=42.0,
        ),
        project_type=ResourceType.SOLAR,
        capacity_mw=50,
    )

    result = calculate_siting_score(request)

    assert result.overall_score < 55
    assert "Low priority" in result.recommendation
    assert len(result.notes) >= 1


def test_wind_project():
    request = SitingRequest(
        location=Location(latitude=41.6, longitude=-93.6, name="Iowa"),
        resource=ResourceData(
            solar_irradiance=4.1,
            wind_speed=8.4,
            land_cost_per_acre=6200,
            grid_distance_km=15.0,
        ),
        project_type=ResourceType.WIND,
        capacity_mw=150,
    )

    result = calculate_siting_score(request)

    assert result.overall_score > 60
    assert result.resource_score > 30
