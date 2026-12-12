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


def register_user(client):
    return client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "Test@12345"
    })


def login_user(client):
    register_user(client)

    return client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "Test@12345"
    })


# TEST 1: Successful Registration
def test_register_success(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json["message"] == "Registration successful"


# TEST 2: Duplicate Email
def test_duplicate_registration(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 409


# TEST 3: Invalid Email
def test_invalid_email(client):
    response = client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "invalid-email",
        "password": "Test@12345"
    })

    assert response.status_code == 400


# TEST 4: Short Password
def test_short_password(client):
    response = client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "short@example.com",
        "password": "123"
    })

    assert response.status_code == 400


# TEST 5: Successful Login
def test_login_success(client):
    response = login_user(client)

    assert response.status_code == 200
    assert "token" in response.json


# TEST 6: Invalid Password
def test_invalid_password(client):
    register_user(client)

    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "WrongPassword"
    })

    assert response.status_code == 401


# TEST 7: Users API Without Token
def test_users_without_token(client):
    response = client.get("/api/auth/users")

    assert response.status_code == 401


# TEST 8: Users API With Valid Token
def test_users_with_token(client):
    response = login_user(client)

    token = response.json["token"]

    users_response = client.get(
        "/api/auth/users",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert users_response.status_code == 200
    assert users_response.json["count"] == 1
# SECURITY TEST 9: Invalid JWT Token
def test_users_with_invalid_token(client):
    response = client.get(
        "/api/auth/users",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401


# SECURITY TEST 10: Empty Bearer Token
def test_users_with_empty_token(client):
    response = client.get(
        "/api/auth/users",
        headers={"Authorization": "Bearer "}
    )

    assert response.status_code == 401


# SECURITY TEST 11: Missing Registration Fields
def test_register_missing_fields(client):
    response = client.post("/api/auth/register", json={
        "name": "Test User"
    })

    assert response.status_code == 400


# SECURITY TEST 12: Missing Login Credentials
def test_login_missing_credentials(client):
    response = client.post("/api/auth/login", json={
        "email": "test@example.com"
    })

    assert response.status_code == 400


# SECURITY TEST 13: Invalid JSON Registration
def test_register_invalid_json(client):
    response = client.post(
        "/api/auth/register",
        data="invalid-json",
        content_type="application/json"
    )

    assert response.status_code == 400