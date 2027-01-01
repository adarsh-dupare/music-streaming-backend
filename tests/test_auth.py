def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_and_login_flow(client):
    register = client.post(
        "/auth/register",
        json={"email": "Adarsh@Example.com", "display_name": "Adarsh", "password": "strongpass123"},
    )
    assert register.status_code == 201
    body = register.json()
    assert body["email"] == "adarsh@example.com"
    assert "password" not in body and "hashed_password" not in body

    login = client.post(
        "/auth/login",
        data={"username": "adarsh@example.com", "password": "strongpass123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    assert login.json()["token_type"] == "bearer"

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["display_name"] == "Adarsh"


def test_duplicate_email_is_rejected(client):
    payload = {"email": "dup@example.com", "display_name": "A", "password": "strongpass123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    second = client.post("/auth/register", json=payload)
    assert second.status_code == 400


def test_login_with_wrong_password_fails(client):
    client.post(
        "/auth/register",
        json={"email": "a@example.com", "display_name": "A", "password": "strongpass123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "a@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_me_requires_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer bad.token.value"}).status_code == 401


def test_short_password_is_rejected(client):
    response = client.post(
        "/auth/register",
        json={"email": "short@example.com", "display_name": "A", "password": "123"},
    )
    assert response.status_code == 422
