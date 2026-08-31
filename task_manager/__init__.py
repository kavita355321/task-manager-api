"""Flask application factory for the Task Manager API."""

from pathlib import Path

from flask import Flask

from task_manager.cli import register_commands
from task_manager.config import Config
from task_manager.errors import register_error_handlers
from task_manager.extensions import db
from task_manager.routes import api


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure an isolated Flask application instance."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    app.register_blueprint(api)
    register_error_handlers(app)
    register_commands(app)

    if app.config.get("AUTO_CREATE_DB", True):
        with app.app_context():
            db.create_all()
    return app
