"""Basic API tests — intentionally limited coverage for the demo."""


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_task(client):
    resp = client.post("/tasks", json={"title": "Write tests"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Write tests"
    assert data["status"] == "todo"
    assert data["priority"] == "medium"


def test_get_task(client):
    create = client.post("/tasks", json={"title": "Find me"})
    task_id = create.json()["id"]
    resp = client.get(f"/tasks/{task_id}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Find me"


def test_get_task_not_found(client):
    resp = client.get("/tasks/nonexistent")
    assert resp.status_code == 404


def test_list_tasks(client):
    client.post("/tasks", json={"title": "Task 1"})
    client.post("/tasks", json={"title": "Task 2"})
    resp = client.get("/tasks")
    assert resp.status_code == 200
    assert len(resp.json()) == 2
