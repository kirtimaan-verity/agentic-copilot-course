"""API tests for reading, filtering, updating and deleting tasks."""
import requests


def test_list_tasks_returns_200_and_a_list(api_base_url):
    """Verifies GET /tasks returns 200 with a JSON list."""
    resp = requests.get(f"{api_base_url}/tasks", timeout=10)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    assert isinstance(resp.json(), list), "GET /tasks should return a list"


def test_filter_by_status_and_priority_returns_only_matches(api_base_url, created_task):
    """Verifies status and priority filters return only matching tasks."""
    resp = requests.get(
        f"{api_base_url}/tasks", params={"status": "active", "priority": "medium"}, timeout=10
    )
    tasks = resp.json()
    assert any(t["id"] == created_task["id"] for t in tasks), "The created task should match"
    assert all(t["status"] == "active" and t["priority"] == "medium" for t in tasks), (
        "Every returned task should match both filters"
    )


def test_search_matches_title(api_base_url, created_task):
    """Verifies the search parameter matches on the title."""
    resp = requests.get(f"{api_base_url}/tasks", params={"search": "Conftest sample"}, timeout=10)
    assert any(t["id"] == created_task["id"] for t in resp.json()), "Search should find the task"


def test_get_task_by_id_returns_the_task(api_base_url, created_task):
    """Verifies GET /tasks/{id} returns the task."""
    resp = requests.get(f"{api_base_url}/tasks/{created_task['id']}", timeout=10)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    assert resp.json()["title"] == created_task["title"], "Title should match"


def test_get_unknown_task_returns_404(api_base_url):
    """Verifies GET /tasks/{id} returns 404 for an id that does not exist."""
    resp = requests.get(f"{api_base_url}/tasks/999999", timeout=10)
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"


def test_update_task_changes_only_the_given_fields(api_base_url, created_task):
    """Verifies PUT /tasks/{id} updates the given fields and keeps the rest."""
    resp = requests.put(
        f"{api_base_url}/tasks/{created_task['id']}",
        json={"status": "completed", "priority": "high"},
        timeout=10,
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert body["status"] == "completed" and body["priority"] == "high", "Fields should update"
    assert body["title"] == created_task["title"], "Title should be unchanged"


def test_update_with_invalid_status_returns_400(api_base_url, created_task):
    """Verifies PUT /tasks/{id} rejects an unknown status."""
    resp = requests.put(
        f"{api_base_url}/tasks/{created_task['id']}", json={"status": "done"}, timeout=10
    )
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    assert "status must be one of" in resp.json()["error"].lower(), "Error should name the rule"


def test_update_unknown_task_returns_404(api_base_url):
    """Verifies PUT /tasks/{id} returns 404 for an id that does not exist."""
    resp = requests.put(f"{api_base_url}/tasks/999999", json={"title": "x"}, timeout=10)
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"


def test_delete_task_returns_204_then_404(api_base_url, test_task_data):
    """Verifies DELETE /tasks/{id} removes the task, and a second delete returns 404."""
    task = requests.post(f"{api_base_url}/tasks", json=test_task_data, timeout=10).json()
    first = requests.delete(f"{api_base_url}/tasks/{task['id']}", timeout=10)
    assert first.status_code == 204, f"Expected 204, got {first.status_code}"
    second = requests.delete(f"{api_base_url}/tasks/{task['id']}", timeout=10)
    assert second.status_code == 404, f"Expected 404, got {second.status_code}"
