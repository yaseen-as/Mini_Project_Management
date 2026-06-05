def _seed_project(client, token, member_ids=None):
    body = {"name": "ProjForTasks", "description": ""}
    if member_ids is not None:
        body["member_ids"] = member_ids
    r = client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {token}"},
        json=body,
    )
    return r.json()["id"]


def _create_task(client, token, project_id, title, assigned_to=None):
    return client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": title, "project_id": project_id, "assigned_to": assigned_to},
    )


def test_developer_only_sees_tasks_in_member_projects(
    client, admin_token, dev_token, seed_users
):
    dev_id = seed_users["dev"].id
    member_project = _seed_project(client, admin_token, member_ids=[dev_id])
    other_project = _seed_project(client, admin_token)

    _create_task(client, admin_token, member_project, "visible-task")
    _create_task(client, admin_token, other_project, "hidden-task")

    r = client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {dev_token}"})
    assert r.status_code == 200
    titles = {t["title"] for t in r.json()["items"]}
    assert "visible-task" in titles
    assert "hidden-task" not in titles

    # Admin sees both tasks regardless of membership.
    r = client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {admin_token}"})
    admin_titles = {t["title"] for t in r.json()["items"]}
    assert {"visible-task", "hidden-task"} <= admin_titles


def test_admin_creates_task_developer_updates_status(client, admin_token, dev_token, seed_users):
    project_id = _seed_project(client, admin_token)
    dev_id = seed_users["dev"].id

    r = client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Wire up CI",
            "description": "github actions",
            "project_id": project_id,
            "assigned_to": dev_id,
            "status": "todo",
        },
    )
    assert r.status_code == 201, r.text
    task_id = r.json()["id"]

    r = client.patch(
        f"/api/v1/tasks/{task_id}/status",
        headers={"Authorization": f"Bearer {dev_token}"},
        json={"status": "in_progress"},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "in_progress"


def test_developer_cannot_create_task(client, dev_token, admin_token):
    project_id = _seed_project(client, admin_token)
    r = client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {dev_token}"},
        json={"title": "x", "project_id": project_id},
    )
    assert r.status_code == 403


def test_developer_cannot_update_others_task_status(client, admin_token, dev_token, seed_users):
    project_id = _seed_project(client, admin_token)
    r = client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Other's task",
            "project_id": project_id,
            "assigned_to": seed_users["admin"].id,
        },
    )
    task_id = r.json()["id"]
    r = client.patch(
        f"/api/v1/tasks/{task_id}/status",
        headers={"Authorization": f"Bearer {dev_token}"},
        json={"status": "done"},
    )
    assert r.status_code == 403


def test_list_tasks_filters(client, admin_token, seed_users):
    project_id = _seed_project(client, admin_token)
    dev_id = seed_users["dev"].id
    for title, status, assignee in [
        ("a", "todo", dev_id),
        ("b", "in_progress", dev_id),
        ("c", "done", None),
    ]:
        client.post(
            "/api/v1/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "title": title,
                "project_id": project_id,
                "assigned_to": assignee,
                "status": status,
            },
        )

    r = client.get(
        f"/api/v1/tasks?project_id={project_id}&status=todo",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.status_code == 200
    titles = [t["title"] for t in r.json()["items"]]
    assert titles == ["a"]

    r = client.get(
        f"/api/v1/tasks?assigned_to={dev_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert r.json()["total"] == 2


def test_assign_task(client, admin_token, seed_users):
    project_id = _seed_project(client, admin_token)
    r = client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"title": "unassigned", "project_id": project_id},
    )
    task_id = r.json()["id"]
    r = client.patch(
        f"/api/v1/tasks/{task_id}/assign",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"assigned_to": seed_users["dev"].id},
    )
    assert r.status_code == 200
    assert r.json()["assigned_to"] == seed_users["dev"].id
