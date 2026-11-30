
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def mock_authenticated_user(mock_verify, mock_session):
    mock_verify.return_value = {"sub": "company-a-test-user"}

    mock_db = MagicMock()
    mock_session.return_value.__enter__.return_value = mock_db

    mock_db.execute.return_value.first.return_value = MagicMock(
        tenant_id="11111111-1111-4111-8111-111111111111"
    )

    return mock_db


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_create_task(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)

    response = client.post(
        "/tasks",
        json={
            "title": "Test SaaS Task",
            "description": "Testing task creation"
        },
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task created"
    assert response.json()["tenant_id"] == "11111111-1111-4111-8111-111111111111"

    mock_db.commit.assert_called_once()


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_list_tasks(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)

    mock_db.execute.return_value.mappings.return_value.all.return_value = [
        {
            "id": "test-task-id",
            "title": "Test Task",
            "description": "Testing",
            "status": "PENDING"
        }
    ]

    response = client.get(
        "/tasks",
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Task"

    executed_query = mock_db.execute.call_args.args[0]
    assert "WHERE tenant_id = :tenant_id" in str(executed_query)


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_update_task(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)
    mock_db.execute.return_value.rowcount = 1

    response = client.put(
        "/tasks/test-task-id",
        json={"status": "COMPLETED"},
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task updated successfully"
    mock_db.commit.assert_called_once()


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_delete_task(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)
    mock_db.execute.return_value.rowcount = 1

    response = client.delete(
        "/tasks/test-task-id",
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted"
    mock_db.commit.assert_called_once()


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_update_other_tenant_task_returns_404(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)
    mock_db.execute.return_value.rowcount = 0

    response = client.put(
        "/tasks/company-b-task-id",
        json={"status": "COMPLETED"},
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    executed_query = mock_db.execute.call_args.args[0]
    assert "AND tenant_id = :tenant_id" in str(executed_query)


@patch("backend.main.SessionLocal")
@patch("backend.main.verify_id_token")
def test_delete_other_tenant_task_returns_404(mock_verify, mock_session):
    mock_db = mock_authenticated_user(mock_verify, mock_session)
    mock_db.execute.return_value.rowcount = 0

    response = client.delete(
        "/tasks/company-b-task-id",
        cookies={"cognito_id": "valid-test-token"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    executed_query = mock_db.execute.call_args.args[0]
    assert "AND tenant_id = :tenant_id" in str(executed_query)
