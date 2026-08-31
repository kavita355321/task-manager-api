from datetime import date, timedelta


def test_empty_task_list_has_pagination(client):
    response = client.get("/api/v1/tasks")
    body = response.get_json()
    assert response.status_code == 200
    assert body["data"] == []
    assert body["pagination"]["total_items"] == 0


def test_create_and_get_task(client, create_task):
    created = create_task()
    response = client.get(f"/api/v1/tasks/{created['id']}")
    task = response.get_json()["data"]
    assert response.status_code == 200
    assert task["title"] == "Prepare weekly report"
    assert task["status"] == "todo"
    assert task["priority"] == "high"
    assert task["completed"] is False
    assert task["created_at"].endswith("Z")


def test_create_completed_task_sets_completion_time(client):
    response = client.post(
        "/api/v1/tasks", json={"title": "Publish notes", "status": "completed"}
    )
    task = response.get_json()["data"]
    assert response.status_code == 201
    assert task["completed"] is True
    assert task["completed_at"] is not None


def test_completed_boolean_remains_backwards_compatible(client):
    response = client.post(
        "/api/v1/tasks", json={"title": "Old client task", "completed": True}
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["status"] == "completed"


def test_missing_title_returns_field_error(client):
    response = client.post("/api/v1/tasks", json={"priority": "high"})
    body = response.get_json()["error"]
    assert response.status_code == 400
    assert body["code"] == "validation_error"
    assert body["details"]["title"] == "Title is required."


def test_invalid_fields_are_reported_together(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Test",
            "priority": "urgent",
            "status": "blocked",
            "due_date": "2030-02-30",
        },
    )
    details = response.get_json()["error"]["details"]
    assert response.status_code == 400
    assert set(details) == {"priority", "status", "due_date"}


def test_field_types_and_lengths_are_validated(client):
    cases = [
        ({"title": 123}, "title"),
        ({"title": " "}, "title"),
        ({"title": "x" * 121}, "title"),
        ({"title": "Test", "description": 123}, "description"),
        ({"title": "Test", "description": "x" * 1001}, "description"),
        ({"title": "Test", "due_date": 20300101}, "due_date"),
        ({"title": "Test", "completed": "yes"}, "completed"),
    ]
    for payload, field in cases:
        response = client.post("/api/v1/tasks", json=payload)
        assert response.status_code == 400
        assert field in response.get_json()["error"]["details"]


def test_null_description_is_normalised_to_empty_string(client):
    response = client.post(
        "/api/v1/tasks", json={"title": "Test", "description": None}
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["description"] == ""


def test_completed_alias_cannot_conflict_with_status(client):
    response = client.post(
        "/api/v1/tasks",
        json={"title": "Test", "status": "in_progress", "completed": False},
    )
    assert response.status_code == 400
    assert "conflicts" in response.get_json()["error"]["details"]["completed"]


def test_non_object_json_body_is_rejected(client):
    response = client.post("/api/v1/tasks", json=["not", "an", "object"])
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "invalid_payload"


def test_unknown_payload_field_is_rejected(client):
    response = client.post(
        "/api/v1/tasks", json={"title": "Test", "internal_note": "not allowed"}
    )
    assert response.status_code == 400
    assert response.get_json()["error"]["details"]["unknown_fields"] == [
        "internal_note"
    ]


def test_patch_updates_only_supplied_fields(client, create_task):
    created = create_task()
    response = client.patch(
        f"/api/v1/tasks/{created['id']}",
        json={"status": "in_progress"},
    )
    task = response.get_json()["data"]
    assert response.status_code == 200
    assert task["status"] == "in_progress"
    assert task["title"] == created["title"]
    assert task["priority"] == "high"


def test_patch_completion_and_reopening_updates_timestamp(client, create_task):
    created = create_task()
    completed = client.patch(
        f"/api/v1/tasks/{created['id']}", json={"status": "completed"}
    ).get_json()["data"]
    assert completed["completed_at"] is not None
    reopened = client.patch(
        f"/api/v1/tasks/{created['id']}", json={"status": "todo"}
    ).get_json()["data"]
    assert reopened["completed_at"] is None


def test_put_replaces_optional_fields_with_defaults(client, create_task):
    created = create_task(priority="high", status="in_progress")
    response = client.put(
        f"/api/v1/tasks/{created['id']}", json={"title": "Replacement title"}
    )
    task = response.get_json()["data"]
    assert response.status_code == 200
    assert task["description"] == ""
    assert task["status"] == "todo"
    assert task["priority"] == "medium"
    assert task["due_date"] is None


def test_empty_patch_is_rejected(client, create_task):
    created = create_task()
    response = client.patch(f"/api/v1/tasks/{created['id']}", json={})
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "validation_error"


def test_delete_task_returns_no_content(client, create_task):
    created = create_task()
    response = client.delete(f"/api/v1/tasks/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/api/v1/tasks/{created['id']}").status_code == 404


def test_missing_task_returns_specific_error(client):
    response = client.get("/api/v1/tasks/999")
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "task_not_found"


def test_filters_search_and_sorting(client, create_task):
    create_task(title="Write API docs", status="in_progress", priority="high")
    create_task(title="Archive notes", status="completed", priority="low")
    create_task(title="Write release notes", status="todo", priority="medium")

    filtered = client.get("/api/v1/tasks?status=in_progress&priority=high")
    assert [item["title"] for item in filtered.get_json()["data"]] == [
        "Write API docs"
    ]

    searched = client.get("/api/v1/tasks?q=write&sort=title&order=asc")
    assert [item["title"] for item in searched.get_json()["data"]] == [
        "Write API docs",
        "Write release notes",
    ]


def test_pagination_metadata_is_correct(client, create_task):
    for number in range(5):
        create_task(title=f"Task {number}")
    response = client.get("/api/v1/tasks?page=2&per_page=2&sort=id&order=asc")
    body = response.get_json()
    assert [item["title"] for item in body["data"]] == ["Task 2", "Task 3"]
    assert body["pagination"] == {
        "page": 2,
        "per_page": 2,
        "total_items": 5,
        "total_pages": 3,
        "has_next": True,
        "has_previous": True,
    }


def test_overdue_filter_excludes_completed_tasks(client, create_task):
    past = (date.today() - timedelta(days=1)).isoformat()
    future = (date.today() + timedelta(days=1)).isoformat()
    create_task(title="Overdue open", due_date=past, status="todo")
    create_task(title="Past but completed", due_date=past, status="completed")
    create_task(title="Future task", due_date=future, status="todo")
    response = client.get("/api/v1/tasks?overdue=true")
    assert [item["title"] for item in response.get_json()["data"]] == [
        "Overdue open"
    ]


def test_invalid_query_parameters_return_json_error(client):
    for query in (
        "per_page=101",
        "page=zero",
        "status=blocked",
        "priority=urgent",
        "overdue=yes",
        "sort=password",
        "order=sideways",
    ):
        response = client.get(f"/api/v1/tasks?{query}")
        assert response.status_code == 400
        assert response.get_json()["error"]["code"] == "invalid_query"

    long_search = client.get(f"/api/v1/tasks?q={'x' * 101}")
    assert long_search.status_code == 400


def test_malformed_json_returns_json_error(client):
    response = client.post(
        "/api/v1/tasks", data='{"title":', content_type="application/json"
    )
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "invalid_json"


def test_wrong_method_returns_json_error(client):
    response = client.post("/api/v1/health")
    assert response.status_code == 405
    assert response.get_json()["error"]["code"] == "method_not_allowed"
