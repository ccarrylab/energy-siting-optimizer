import pytest

from app.models.siting import Location, ResourceData, ResourceType, SitingRequest
from app.services.optimizer import calculate_siting_score


def _request(project_type=ResourceType.SOLAR, solar=6.0, wind=9.0, land=0.0, grid=0.0):
    return SitingRequest(
        location=Location(latitude=0.0, longitude=0.0),
        resource=ResourceData(
            solar_irradiance=solar,
            wind_speed=wind,
            land_cost_per_acre=land,
            grid_distance_km=grid,
        ),
        project_type=project_type,
    )


def test_readme_example_scores_as_documented():
    """Keeps the README example response in sync with the scoring code."""
    request = SitingRequest(
        location=Location(latitude=33.45, longitude=-112.07, name="Phoenix Area"),
        resource=ResourceData(
            solar_irradiance=6.2,
            wind_speed=3.5,
            land_cost_per_acre=4500,
            grid_distance_km=8.0,
        ),
        project_type=ResourceType.SOLAR,
    )

    result = calculate_siting_score(request)

    assert result.resource_score == 40.0
    assert result.cost_score == 21.0
    assert result.grid_score == 25.2
    assert result.overall_score == 86.2
    assert result.notes == []


@pytest.mark.parametrize(
    "land, expected_cost",
    [(0, 30.0), (3000, 24.0), (15000, 0.0), (20000, 0.0)],
)
def test_cost_score_curve(land, expected_cost):
    assert calculate_siting_score(_request(land=land)).cost_score == expected_cost


@pytest.mark.parametrize(
    "grid, expected_grid",
    [(0, 30.0), (10, 24.0), (50, 0.0), (80, 0.0)],
)
def test_grid_score_curve(grid, expected_grid):
    assert calculate_siting_score(_request(grid=grid)).grid_score == expected_grid


def test_solar_resource_caps_at_full_irradiance():
    assert calculate_siting_score(_request(solar=6.0)).resource_score == 40.0
    assert calculate_siting_score(_request(solar=9.0)).resource_score == 40.0


def test_wind_resource_scales_to_nine_mps():
    result = calculate_siting_score(_request(ResourceType.WIND, wind=4.5))
    assert result.resource_score == 20.0


def test_hybrid_splits_resource_points_evenly():
    result = calculate_siting_score(_request(ResourceType.HYBRID, solar=3.0, wind=4.5))
    # Each technology contributes half of the 40 resource points at its benchmark.
    assert result.resource_score == 10.0 + 10.0


# Full resource (40) + land cost + grid distance. Land cost sets cost points
# (30 - 2 per $1k/acre); grid distance sets grid points (30 - 0.6 per km).
@pytest.mark.parametrize(
    "land, grid, expected_overall, expected_prefix",
    [
        (0, 500 / 12, 75.0, "Strong candidate"),       # grid 5 pts -> 75.0 exactly
        (0, 42, 74.8, "Moderate potential"),           # just under strong
        (7500, 50, 55.0, "Moderate potential"),        # cost 15, grid 0 -> 55.0 exactly
        (7550, 50, 54.9, "Low priority"),              # just under moderate
    ],
)
def test_recommendation_thresholds(land, grid, expected_overall, expected_prefix):
    result = calculate_siting_score(_request(solar=6.0, land=land, grid=grid))
    assert result.overall_score == pytest.approx(expected_overall, abs=0.05)
    assert result.recommendation.startswith(expected_prefix)


def test_notes_emitted_for_weak_inputs():
    result = calculate_siting_score(
        _request(solar=3.0, land=13000, grid=30)
    )
    assert "Solar irradiance is below preferred threshold" in result.notes
    assert "Land cost is high — may impact project economics" in result.notes
    assert "Significant distance to grid interconnection" in result.notes


def test_no_notes_for_good_inputs():
    result = calculate_siting_score(_request(solar=6.0, land=3000, grid=5))
    assert result.notes == []


def test_hybrid_notes_flag_weak_solar_and_wind():
    result = calculate_siting_score(_request(ResourceType.HYBRID, solar=3.0, wind=4.5))
    assert "Solar irradiance is below preferred threshold" in result.notes
    assert "Wind speed is marginal for commercial projects" in result.notes


def test_hybrid_has_no_notes_for_good_resources():
    result = calculate_siting_score(_request(ResourceType.HYBRID, solar=6.0, wind=9.0))
    assert result.notes == []
