from app.models.siting import SitingRequest, SitingScore, ResourceType

def calculate_siting_score(request: SitingRequest) -> SitingScore:
    """
    Simple deterministic scoring function.
    In a real system this would pull from weather models, GIS layers, 
    transmission data, etc. Here we keep it transparent and testable.
    """
    resource = request.resource
    notes = []

    # --- Resource quality (0-40 points) ---
    if request.project_type == ResourceType.SOLAR:
        # Good solar is ~5.0+ kWh/m²/day
        resource_score = min(40.0, (resource.solar_irradiance / 6.0) * 40)
        if resource.solar_irradiance < 4.0:
            notes.append("Solar irradiance is below preferred threshold")
    elif request.project_type == ResourceType.WIND:
        # Good wind is ~7+ m/s
        resource_score = min(40.0, (resource.wind_speed / 9.0) * 40)
        if resource.wind_speed < 5.5:
            notes.append("Wind speed is marginal for commercial projects")
    else:  # HYBRID
        solar_part = min(20.0, (resource.solar_irradiance / 6.0) * 20)
        wind_part = min(20.0, (resource.wind_speed / 9.0) * 20)
        resource_score = solar_part + wind_part

    # --- Cost score (0-30 points) — lower land cost is better ---
    # Assume $15k/acre is expensive, $3k is attractive
    cost_score = max(0.0, 30.0 - (resource.land_cost_per_acre / 1000) * 2)
    if resource.land_cost_per_acre > 12000:
        notes.append("Land cost is high — may impact project economics")

    # --- Grid proximity (0-30 points) ---
    # Closer is better. 0 km = 30 pts, 50+ km = low score
    grid_score = max(0.0, 30.0 - (resource.grid_distance_km * 0.6))
    if resource.grid_distance_km > 25:
        notes.append("Significant distance to grid interconnection")

    overall = round(resource_score + cost_score + grid_score, 1)

    # Recommendation logic
    if overall >= 75:
        recommendation = "Strong candidate — proceed to detailed feasibility"
    elif overall >= 55:
        recommendation = "Moderate potential — further analysis recommended"
    else:
        recommendation = "Low priority — significant constraints present"

    return SitingScore(
        overall_score=overall,
        resource_score=round(resource_score, 1),
        cost_score=round(cost_score, 1),
        grid_score=round(grid_score, 1),
        recommendation=recommendation,
        notes=notes
    )
