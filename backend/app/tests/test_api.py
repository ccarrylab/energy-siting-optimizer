from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

VALID_REQUEST = {
    "location": {"latitude": 33.45, "longitude": -112.07, "name": "Phoenix Area"},
    "resource": {
        "solar_irradiance": 6.2,
        "wind_speed": 3.5,
        "land_cost_per_acre": 4500,
        "grid_distance_km": 8.0,
    },
    "project_type": "solar",
    # Older clients still send capacity_mw; the API must ignore it, not reject it.
    "capacity_mw": 100,
}


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_score_valid_request():
    response = client.post("/api/v1/siting/score", json=VALID_REQUEST)
    assert response.status_code == 200
    body = response.json()
    assert body["overall_score"] >= 75
    assert "Strong candidate" in body["recommendation"]


def test_unknown_fields_are_ignored():
    response = client.post("/api/v1/siting/score", json={**VALID_REQUEST, "elevation_m": 300})
    assert response.status_code == 200


def test_score_hybrid_request():
    request = {**VALID_REQUEST, "project_type": "hybrid"}
    response = client.post("/api/v1/siting/score", json=request)
    assert response.status_code == 200


def test_rejects_latitude_out_of_range():
    request = {**VALID_REQUEST, "location": {**VALID_REQUEST["location"], "latitude": 200}}
    response = client.post("/api/v1/siting/score", json=request)
    assert response.status_code == 422
    fields = [".".join(str(p) for p in issue["loc"]) for issue in response.json()["detail"]]
    assert any("latitude" in field for field in fields)


def test_rejects_unknown_project_type():
    request = {**VALID_REQUEST, "project_type": "geothermal"}
    response = client.post("/api/v1/siting/score", json=request)
    assert response.status_code == 422


def test_rejects_negative_grid_distance():
    request = {**VALID_REQUEST, "resource": {**VALID_REQUEST["resource"], "grid_distance_km": -1}}
    response = client.post("/api/v1/siting/score", json=request)
    assert response.status_code == 422
