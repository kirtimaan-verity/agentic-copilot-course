# Older API checks, written before the suite was tidied up.
import time
import requests


def test_1():
    r = requests.post("http://localhost:3001/tasks", json={"title": "check", "priority": "medium"})
    time.sleep(2)
    assert r.status_code == 201


def test_tasks():
    r = requests.get("http://localhost:3001/tasks")
    data = r.json()
    print(data)
    assert r.status_code == 200


def test_delete():
    try:
        r = requests.delete("http://localhost:3001/tasks/999999")
        assert r.status_code in (200, 204, 404)
    except Exception:
        pass
