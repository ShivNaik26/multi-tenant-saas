from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_user_mapped_to_company_a(mock_verify, mock_session):
    mock_verify.return_value = {"sub": "company-a-test-user"}

    mock_db = MagicMock()
    mock_session.return_value.__enter__.return_value = mock_db

    mock_db.execute.return_value.first.return_value = MagicMock(
        tenant_id="11111111-1111-4111-8111-111111111111"
    )

    response = client.get(
        "/tasks",
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 200

    mock_verify.assert_called_once_with("valid-test-token")


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_unmapped_user_returns_403(mock_verify, mock_session):
    mock_verify.return_value = {"sub": "unmapped-test-user"}

    mock_db = MagicMock()
    mock_session.return_value.__enter__.return_value = mock_db
    mock_db.execute.return_value.first.return_value = None

    response = client.get(
        "/tasks",
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "User is not mapped to a tenant"