def test_login_success(client, seed_users):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.example", "password": "admin123"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "admin@test.example"
    assert body["user"]["role"] == "admin"
    assert body["access_token"]


def test_login_wrong_password(client, seed_users):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.example", "password": "wrong"},
    )
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "invalid_credentials"


def test_me_requires_token(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_returns_current_user(client, admin_token):
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "admin@test.example"
