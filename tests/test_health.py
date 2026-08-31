def test_health_check_reports_database_readiness(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "database": "available",
        "service": "task-manager-api",
        "version": "1.0.0",
    }


def test_api_index_exposes_versioned_links(client):
    response = client.get("/api/v1")
    assert response.status_code == 200
    assert response.get_json()["tasks"] == "/api/v1/tasks"


def test_unknown_route_returns_json_error(client):
    response = client.get("/api/v1/unknown")
    assert response.status_code == 404
    assert response.is_json
    assert response.get_json()["error"]["code"] == "not_found"
