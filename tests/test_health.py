from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Multi-Tenant SaaS API is running"
    }


@patch("backend.main.engine.connect")
def test_health_endpoint(mock_connect):
    mock_connection = MagicMock()
    mock_connect.return_value.__enter__.return_value = mock_connection

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected"
    }

    mock_connection.execute.assert_called_once()