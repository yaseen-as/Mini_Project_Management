def _create_project(client, token, name="P1", member_ids=None):
    body = {"name": name, "description": "test"}
    if member_ids is not None:
        body["member_ids"] = member_ids
    return client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {token}"},
        json=body,
    )


def _list_projects(client, token):
    r = client.get(
        "/api/v1/projects?page=1&size=100",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    return r.json()


def test_create_and_list_project(client, admin_token):
    r = _create_project(client, admin_token, "Alpha")
    assert r.status_code == 201
    project_id = r.json()["id"]

    ids = [p["id"] for p in _list_projects(client, admin_token)["items"]]
    assert project_id in ids


def test_developer_cannot_create_project(client, dev_token):
    r = _create_project(client, dev_token, "DevProj")
    assert r.status_code == 403


def test_admin_can_delete_project(client, admin_token):
    project_id = _create_project(client, admin_token, "ToDelete").json()["id"]
    r = client.delete(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.status_code == 204


def test_membership_scopes_project_visibility(client, admin_token, dev_token, seed_users):
    dev_id = seed_users["dev"].id

    mine = _create_project(client, admin_token, "DevVisible", member_ids=[dev_id])
    assert mine.status_code == 201, mine.text
    mine_id = mine.json()["id"]
    assert mine.json()["member_ids"] == [dev_id]

    hidden_id = _create_project(client, admin_token, "DevHidden").json()["id"]

    # Developer only sees the project they're a member of.
    dev_ids = [p["id"] for p in _list_projects(client, dev_token)["items"]]
    assert mine_id in dev_ids
    assert hidden_id not in dev_ids

    # Admin sees every project regardless of membership.
    admin_ids = [p["id"] for p in _list_projects(client, admin_token)["items"]]
    assert {mine_id, hidden_id} <= set(admin_ids)


def test_create_project_with_unknown_member_fails(client, admin_token):
    r = _create_project(client, admin_token, "BadMembers", member_ids=[999999])
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "member_not_found"


def test_update_project(client, admin_token):
    pid = _create_project(client, admin_token, "Beta").json()["id"]
    r = client.patch(
        f"/api/v1/projects/{pid}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Beta-renamed"},
    )
    assert r.status_code == 200
    assert r.json()["name"] == "Beta-renamed"
