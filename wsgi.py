"""WSGI entry point for production servers."""

from task_manager import create_app

app = create_app()
