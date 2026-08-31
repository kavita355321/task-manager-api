"""Database convenience commands for local development."""

import click
from flask import Flask

from task_manager.extensions import db
from task_manager.models import Task


def register_commands(app: Flask) -> None:
    """Register explicit database initialisation and demo-data commands."""

    @app.cli.command("init-db")
    def init_db() -> None:
        """Create database tables."""
        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("seed-demo-data")
    def seed_demo_data() -> None:
        """Add non-sensitive sample tasks when the database is empty."""
        if db.session.scalar(db.select(db.func.count(Task.id))):
            click.echo("Database already contains tasks; no demo data added.")
            return
        db.session.add_all(
            [
                Task(title="Review weekly priorities", priority="high"),
                Task(title="Document API endpoints", status="in_progress"),
                Task(title="Archive completed notes", status="completed", priority="low"),
            ]
        )
        db.session.commit()
        click.echo("Three demo tasks added.")
