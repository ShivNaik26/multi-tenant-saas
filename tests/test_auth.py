from fastapi import HTTPException
from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_tasks_without_cookie_returns_401():
    response = client.get("/tasks")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required"


@patch("backend.main.verify_id_token")
def test_invalid_token_returns_401(mock_verify):
    mock_verify.side_effect = HTTPException(
        status_code=401,
        detail="Invalid token"
    )

    response = client.get(
        "/tasks",
        cookies={"cognito_id": "invalid-token"}
    )

    assert response.status_code == 401