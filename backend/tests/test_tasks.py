import pytest

from app import create_app, db


@pytest.fixture
def client():
    app = create_app()

    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()


def create_user(client, name, email):
    return client.post("/api/auth/register", json={
        "name": name,
        "email": email,
        "password": "Test@12345"
    })


def login(client, email):
    response = client.post("/api/auth/login", json={
        "email": email,
        "password": "Test@12345"
    })

    return response.json["token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def setup_users(client):
    create_user(client, "Creator", "creator@example.com")
    create_user(client, "Assignee", "assignee@example.com")
    create_user(client, "Other", "other@example.com")

    return (
        login(client, "creator@example.com"),
        login(client, "assignee@example.com"),
        login(client, "other@example.com")
    )


def create_sample_task(client, token, assigned_to=None):
    return client.post(
        "/api/tasks/",
        headers=auth_headers(token),
        json={
            "title": "Test Task",
            "description": "Testing TaskFlow",
            "priority": "High",
            "status": "Pending",
            "assigned_to": assigned_to
        }
    )


# TEST 1: Create Task
def test_create_task(client):
    creator, _, _ = setup_users(client)

    response = create_sample_task(client, creator)

    assert response.status_code == 201
    assert response.json["task"]["title"] == "Test Task"


# TEST 2: Create Task Without Token
def test_create_task_without_token(client):
    response = client.post("/api/tasks/", json={
        "title": "Unauthorized Task"
    })

    assert response.status_code == 401


# TEST 3: Create Task With Invalid Priority
def test_invalid_task_priority(client):
    creator, _, _ = setup_users(client)

    response = client.post(
        "/api/tasks/",
        headers=auth_headers(creator),
        json={
            "title": "Invalid Task",
            "priority": "Urgent"
        }
    )

    assert response.status_code == 400


# TEST 4: Get Tasks
def test_get_tasks(client):
    creator, _, _ = setup_users(client)

    create_sample_task(client, creator)

    response = client.get(
        "/api/tasks/",
        headers=auth_headers(creator)
    )

    assert response.status_code == 200
    assert response.json["count"] == 1


# TEST 5: Get Single Task
def test_get_single_task(client):
    creator, _, _ = setup_users(client)

    created = create_sample_task(client, creator)
    task_id = created.json["task"]["id"]

    response = client.get(
        f"/api/tasks/{task_id}",
        headers=auth_headers(creator)
    )

    assert response.status_code == 200


# TEST 6: Update Task By Creator
def test_update_task_by_creator(client):
    creator, _, _ = setup_users(client)

    created = create_sample_task(client, creator)
    task_id = created.json["task"]["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=auth_headers(creator),
        json={"title": "Updated Task"}
    )

    assert response.status_code == 200
    assert response.json["task"]["title"] == "Updated Task"


# TEST 7: Assigned User Can Update Status
def test_assigned_user_update_status(client):
    creator, assignee, _ = setup_users(client)

    created = create_sample_task(
        client, creator, assigned_to=2
    )

    task_id = created.json["task"]["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=auth_headers(assignee),
        json={"status": "In Progress"}
    )

    assert response.status_code == 200
    assert response.json["task"]["status"] == "In Progress"


# TEST 8: Assigned User Cannot Update Title
def test_assigned_user_cannot_update_title(client):
    creator, assignee, _ = setup_users(client)

    created = create_sample_task(
        client, creator, assigned_to=2
    )

    task_id = created.json["task"]["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=auth_headers(assignee),
        json={"title": "Unauthorized Update"}
    )

    assert response.status_code == 403


# TEST 9: Other User Cannot Access Task
def test_other_user_cannot_access_task(client):
    creator, _, other = setup_users(client)

    created = create_sample_task(client, creator)
    task_id = created.json["task"]["id"]

    response = client.get(
        f"/api/tasks/{task_id}",
        headers=auth_headers(other)
    )

    assert response.status_code == 403


# TEST 10: Assigned User Cannot Delete Task
def test_assigned_user_cannot_delete_task(client):
    creator, assignee, _ = setup_users(client)

    created = create_sample_task(
        client, creator, assigned_to=2
    )

    task_id = created.json["task"]["id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers=auth_headers(assignee)
    )

    assert response.status_code == 403


# TEST 11: Creator Can Delete Task
def test_creator_can_delete_task(client):
    creator, _, _ = setup_users(client)

    created = create_sample_task(client, creator)
    task_id = created.json["task"]["id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers=auth_headers(creator)
    )

    assert response.status_code == 200


# TEST 12: Dashboard Statistics
def test_dashboard_statistics(client):
    creator, _, _ = setup_users(client)

    create_sample_task(client, creator)

    response = client.get(
        "/api/tasks/dashboard",
        headers=auth_headers(creator)
    )

    assert response.status_code == 200
    assert response.json["total_tasks"] == 1
    assert response.json["pending_tasks"] == 1
    assert response.json["high_priority_tasks"] == 1
# SECURITY TEST 13: Get Tasks With Invalid Token
def test_get_tasks_with_invalid_token(client):
    response = client.get(
        "/api/tasks/",
        headers={"Authorization": "Bearer invalid.token"}
    )

    assert response.status_code == 401


# SECURITY TEST 14: Update Task Without Token
def test_update_task_without_token(client):
    response = client.put(
        "/api/tasks/1",
        json={"title": "Unauthorized Update"}
    )

    assert response.status_code == 401


# SECURITY TEST 15: Delete Task Without Token
def test_delete_task_without_token(client):
    response = client.delete("/api/tasks/1")

    assert response.status_code == 401


# SECURITY TEST 16: Access Non-Existent Task
def test_access_nonexistent_task(client):
    creator, _, _ = setup_users(client)

    response = client.get(
        "/api/tasks/9999",
        headers=auth_headers(creator)
    )

    assert response.status_code == 404


# SECURITY TEST 17: Invalid Task Status
def test_invalid_task_status(client):
    creator, _, _ = setup_users(client)

    response = client.post(
        "/api/tasks/",
        headers=auth_headers(creator),
        json={
            "title": "Invalid Status Task",
            "priority": "High",
            "status": "Started"
        }
    )

    assert response.status_code == 400


# SECURITY TEST 18: Assign Task To Non-Existent User
def test_assign_task_to_nonexistent_user(client):
    creator, _, _ = setup_users(client)

    response = create_sample_task(
        client, creator, assigned_to=9999
    )

    assert response.status_code == 400
def test_assign_task_to_nonexistent_user(client):
    creator, _, _ = setup_users(client)

    response = create_sample_task(
        client, creator, assigned_to=9999
    )

    assert response.status_code == 404