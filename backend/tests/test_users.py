def test_admin_can_create_user(client, admin_token):
    r = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "Charlie",
            "email": "charlie@test.example",
            "password": "charliepass",
            "role": "developer",
        },
    )
    assert r.status_code == 201, r.text
    assert r.json()["email"] == "charlie@test.example"
    assert r.json()["role"] == "developer"


def test_developer_cannot_create_user(client, dev_token):
    r = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {dev_token}"},
        json={
            "name": "Eve",
            "email": "eve@test.example",
            "password": "evepass1234",
            "role": "developer",
        },
    )
    assert r.status_code == 403


def test_duplicate_email_is_rejected(client, admin_token):
    payload = {
        "name": "Dup",
        "email": "dup@test.example",
        "password": "duppass1234",
        "role": "developer",
    }
    r1 = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert r1.status_code == 201
    r2 = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert r2.status_code == 409


def test_list_users_paginated(client, admin_token):
    r = client.get(
        "/api/v1/users?page=1&size=10",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "items" in body and "total" in body and "page" in body
