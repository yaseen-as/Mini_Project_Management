def _create_project(client, token, name="P1"):
    return client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": name, "description": "test"},
    )


def test_create_and_list_project(client, admin_token):
    r = _create_project(client, admin_token, "Alpha")
    assert r.status_code == 201
    project_id = r.json()["id"]

    r = client.get(
        "/api/v1/projects?page=1&size=10",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.status_code == 200
    ids = [p["id"] for p in r.json()["items"]]
    assert project_id in ids


def test_developer_can_create_but_not_delete_project(client, admin_token, dev_token):
    r = _create_project(client, dev_token, "DevProj")
    assert r.status_code == 201
    project_id = r.json()["id"]

    r = client.delete(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {dev_token}"},
    )
    assert r.status_code == 403

    r = client.delete(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.status_code == 204


def test_update_project(client, admin_token):
    pid = _create_project(client, admin_token, "Beta").json()["id"]
    r = client.patch(
        f"/api/v1/projects/{pid}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Beta-renamed"},
    )
    assert r.status_code == 200
    assert r.json()["name"] == "Beta-renamed"
