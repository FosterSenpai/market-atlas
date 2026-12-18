from fastapi.testclient import TestClient

from market_atlas.main import app

# Test client
# Allows sending simulated HTTP requests directly to API
client = TestClient(app)


def test_fastapi_app_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
