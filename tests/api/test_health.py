"""API health check."""
import requests


def test_health_returns_200(api_base_url: str) -> None:
    """Verifies GET /health answers 200 while the API is running."""
    resp = requests.get(f"{api_base_url}/health", timeout=10)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
