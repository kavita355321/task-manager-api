"""Environment-driven application configuration."""

import os


def database_url() -> str:
    """Return a SQLAlchemy-compatible database URL."""
    value = os.getenv("DATABASE_URL", "sqlite:///tasks.db")
    if value.startswith("postgres://"):
        return value.replace("postgres://", "postgresql://", 1)
    return value


class Config:
    """Safe defaults that can be overridden by environment variables."""

    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024
    JSON_SORT_KEYS = False
    AUTO_CREATE_DB = True
    API_VERSION = "1.0.0"
