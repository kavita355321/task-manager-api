import pytest

from task_manager import create_app
from task_manager.extensions import db


@pytest.fixture()
def app():
    application = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SECRET_KEY": "test-only-key",
        }
    )
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def create_task(client):
    def _create(**overrides):
        payload = {
            "title": "Prepare weekly report",
            "description": "Summarise delivery metrics",
            "priority": "high",
            "due_date": "2030-01-31",
        }
        payload.update(overrides)
        response = client.post("/api/v1/tasks", json=payload)
        assert response.status_code == 201
        return response.get_json()["data"]

    return _create
