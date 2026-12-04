from app.models.siting import Location, ResourceData, SitingRequest, ResourceType
from app.services.optimizer import calculate_siting_score


def _request(project_type, solar=4.0, wind=4.0, land=5000, grid=10.0):
    return SitingRequest(
        location=Location(latitude=35.0, longitude=-100.0),
        resource=ResourceData(
            solar_irradiance=solar,
            wind_speed=wind,
            land_cost_per_acre=land,
            grid_distance_km=grid,
        ),
        project_type=project_type,
    )


def test_hybrid_at_full_resource_scores_maximum_resource_points():
    result = calculate_siting_score(
        _request(ResourceType.HYBRID, solar=6.0, wind=9.0, land=0, grid=0)
    )
    assert result.resource_score == 40.0
    assert result.overall_score == 100.0


def test_cost_score_is_floored_at_zero():
    result = calculate_siting_score(_request(ResourceType.SOLAR, land=20000))
    assert result.cost_score == 0.0


def test_grid_score_is_floored_at_zero():
    result = calculate_siting_score(_request(ResourceType.SOLAR, grid=60))
    assert result.grid_score == 0.0
    assert any("grid" in note.lower() for note in result.notes)
