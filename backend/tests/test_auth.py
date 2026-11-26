def test_register_user_success(client):
    payload = {
        "email": "newmanager@campus.edu",
        "full_name": "New Manager",
        "password": "SecurePassword123",
        "role": "canteen_admin",
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "token" in data
    assert data["user"]["email"] == "newmanager@campus.edu"
    assert data["user"]["full_name"] == "New Manager"


def test_register_duplicate_email(client, admin_user):
    payload = {
        "email": admin_user.email,
        "full_name": "Duplicate User",
        "password": "AnotherPassword123",
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_login_success(client, admin_user):
    payload = {
        "email": admin_user.email,
        "password": "TestPassword123",
    }
    response = client.post("/api/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert data["user"]["id"] == admin_user.id


def test_login_invalid_password(client, admin_user):
    payload = {
        "email": admin_user.email,
        "password": "WrongPassword!",
    }
    response = client.post("/api/auth/login", json=payload)
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_get_current_user_profile(client, auth_headers, admin_user):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == admin_user.email
    assert data["full_name"] == admin_user.full_name


def test_get_current_user_unauthorized(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401

