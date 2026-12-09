from app.models.siting import SitingRequest, SitingScore, ResourceType

# --- Score weights (points; the three components sum to 100) ---
RESOURCE_MAX = 40.0
COST_MAX = 30.0
GRID_MAX = 30.0

# --- Resource benchmarks: value that earns the full resource points ---
SOLAR_FULL_IRRADIANCE = 6.0  # kWh/m²/day
WIND_FULL_SPEED = 9.0        # m/s at hub height
HYBRID_SHARE = 0.5           # hybrid splits RESOURCE_MAX evenly between solar and wind

# --- Penalties ---
COST_PENALTY_PER_1K_ACRE = 2.0  # zero cost points at COST_MAX / 2 * 1000 = $15,000/acre
GRID_PENALTY_PER_KM = 0.6       # zero grid points at GRID_MAX / 0.6 = 50 km

# --- Constraint note thresholds ---
SOLAR_NOTE_BELOW = 4.0      # kWh/m²/day
WIND_NOTE_BELOW = 5.5       # m/s
LAND_COST_NOTE_ABOVE = 12000.0  # $/acre
GRID_NOTE_ABOVE = 25.0      # km

# --- Recommendation thresholds (mirrored in frontend/src/App.tsx) ---
STRONG_CANDIDATE_MIN = 75.0
MODERATE_CANDIDATE_MIN = 55.0


def _scaled(value: float, full_value: float, points: float) -> float:
    """Linear score up to `points`, capped at that maximum."""
    return min(points, (value / full_value) * points)


def _recommend(score: float) -> str:
    if score >= STRONG_CANDIDATE_MIN:
        return "Strong candidate — proceed to detailed feasibility"
    if score >= MODERATE_CANDIDATE_MIN:
        return "Moderate potential — further analysis recommended"
    return "Low priority — significant constraints present"


def calculate_siting_score(request: SitingRequest) -> SitingScore:
    """
    Simple deterministic scoring function.

    Unknown request fields (for example an older client's `capacity_mw`) are
    ignored by the request model. In a real system this would pull from weather
    models, GIS layers, transmission data, etc.
    """
    resource = request.resource
    notes: list[str] = []

    # --- Resource quality (0-40 points) ---
    if request.project_type == ResourceType.SOLAR:
        resource_score = _scaled(resource.solar_irradiance, SOLAR_FULL_IRRADIANCE, RESOURCE_MAX)
        if resource.solar_irradiance < SOLAR_NOTE_BELOW:
            notes.append("Solar irradiance is below preferred threshold")
    elif request.project_type == ResourceType.WIND:
        resource_score = _scaled(resource.wind_speed, WIND_FULL_SPEED, RESOURCE_MAX)
        if resource.wind_speed < WIND_NOTE_BELOW:
            notes.append("Wind speed is marginal for commercial projects")
    else:  # HYBRID
        share = RESOURCE_MAX * HYBRID_SHARE
        solar_part = _scaled(resource.solar_irradiance, SOLAR_FULL_IRRADIANCE, share)
        wind_part = _scaled(resource.wind_speed, WIND_FULL_SPEED, share)
        resource_score = solar_part + wind_part
        if resource.solar_irradiance < SOLAR_NOTE_BELOW:
            notes.append("Solar irradiance is below preferred threshold")
        if resource.wind_speed < WIND_NOTE_BELOW:
            notes.append("Wind speed is marginal for commercial projects")

    # --- Cost score (0-30 points) — lower land cost is better ---
    cost_score = max(0.0, COST_MAX - (resource.land_cost_per_acre / 1000) * COST_PENALTY_PER_1K_ACRE)
    if resource.land_cost_per_acre > LAND_COST_NOTE_ABOVE:
        notes.append("Land cost is high — may impact project economics")

    # --- Grid proximity (0-30 points) — closer is better ---
    grid_score = max(0.0, GRID_MAX - resource.grid_distance_km * GRID_PENALTY_PER_KM)
    if resource.grid_distance_km > GRID_NOTE_ABOVE:
        notes.append("Significant distance to grid interconnection")

    overall = round(resource_score + cost_score + grid_score, 1)

    return SitingScore(
        overall_score=overall,
        resource_score=round(resource_score, 1),
        cost_score=round(cost_score, 1),
        grid_score=round(grid_score, 1),
        recommendation=_recommend(overall),
        notes=notes,
    )
