from task_manager.config import database_url
from task_manager.extensions import db
from task_manager.models import Task


def test_init_db_command(app):
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0
    assert "Database tables created" in result.output


def test_seed_demo_data_runs_only_for_empty_database(app):
    runner = app.test_cli_runner()
    first = runner.invoke(args=["seed-demo-data"])
    assert first.exit_code == 0
    assert "Three demo tasks added" in first.output
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(Task.id))) == 3

    second = runner.invoke(args=["seed-demo-data"])
    assert second.exit_code == 0
    assert "already contains tasks" in second.output


def test_legacy_postgres_url_is_normalised(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgres://example.test/tasks")
    assert database_url() == "postgresql://example.test/tasks"
