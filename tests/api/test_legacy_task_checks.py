"""Legacy smoke checks kept in the API test suite."""
import requests


def test_1(api_base_url):
    response = requests.post(
        f"{api_base_url}/tasks",
        json={"title": "check", "priority": "medium"},
        timeout=10,
    )
    assert response.status_code == 201
    requests.delete(
        f"{api_base_url}/tasks/{response.json()['id']}",
        timeout=10,
    )


def test_tasks(api_base_url):
    response = requests.get(f"{api_base_url}/tasks", timeout=10)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_delete(api_base_url, created_task):
    response = requests.delete(
        f"{api_base_url}/tasks/{created_task['id']}",
        timeout=10,
    )
    assert response.status_code == 204
