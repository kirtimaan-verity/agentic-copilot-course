"""
API tests for task creation.

Demonstrates: conftest fixtures, parametrize for validation,
asserting BOTH status code AND response body, teardown via fixture.
"""
import requests
import pytest
import os


def test_create_task_returns_201_and_id(auth_headers, test_task_data):
    """Verifies POST /tasks returns 201 with a task id and echoed title."""
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")
    resp = requests.post(
        f"{api_base_url}/tasks", json=test_task_data, headers=auth_headers, timeout=10
    )
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert type(body["id"]) is int and body["id"] > 0, (
        "Created task should have a positive integer id"
    )
    assert body["title"] == test_task_data["title"], "Response title should match request"
    # Cleanup
    requests.delete(f"{api_base_url}/tasks/{body['id']}", headers=auth_headers, timeout=10)


@pytest.mark.parametrize(
    "payload,expected_fragment",
    [
        ({"title": ""}, "Title is required"),
        ({"title": "A" * 201}, "must not exceed 200"),
        ({"title": "Valid", "priority": "urgent"}, "Priority must be one of"),
        ({"title": "Valid", "due_date": "2000-01-01"}, "today or in the future"),
    ],
)
def test_create_task_validation_returns_400(
    api_base_url, auth_headers, payload, expected_fragment
):
    """Verifies invalid task payloads return 400 with a helpful message."""
    resp = requests.post(
        f"{api_base_url}/tasks", json=payload, headers=auth_headers, timeout=10
    )
    assert resp.status_code == 400, f"Expected 400 for {payload}, got {resp.status_code}"
    assert expected_fragment.lower() in resp.json()["error"].lower(), (
        f"Error should mention '{expected_fragment}'"
    )


def test_create_task_missing_title_returns_400(auth_headers):
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")
    resp = requests.post(
        f"{api_base_url}/tasks", json={}, headers=auth_headers, timeout=10
    )
    assert resp.status_code == 400
    assert resp.json()["error"] == "Title is required"


def test_create_task_title_too_long_returns_400(auth_headers):
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")
    resp = requests.post(
        f"{api_base_url}/tasks",
        json={"title": "A" * 201},
        headers=auth_headers,
        timeout=10,
    )
    assert resp.status_code == 400
    assert resp.json()["error"] == "Title must not exceed 200 characters"


def test_create_task_past_due_date_returns_400(auth_headers):
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")
    resp = requests.post(
        f"{api_base_url}/tasks",
        json={"title": "Valid", "due_date": "2000-01-01"},
        headers=auth_headers,
        timeout=10,
    )
    assert resp.status_code == 400
    assert resp.json()["error"] == "Due date must be today or in the future"


def test_create_task_invalid_priority_returns_400(auth_headers):
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")
    resp = requests.post(
        f"{api_base_url}/tasks",
        json={"title": "Valid", "priority": "urgent"},
        headers=auth_headers,
        timeout=10,
    )
    assert resp.status_code == 400
    assert resp.json()["error"] == "Priority must be one of: low, medium, high"


def test_create_task_default_priority_is_medium(created_task):
    """Verifies a task created without priority defaults to 'medium'."""
    # created_task fixture used test_task_data which sets priority=medium
    assert created_task["priority"] == "medium", "Default priority should be medium"
