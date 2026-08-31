"""Database models for task records."""

from datetime import UTC, datetime

from task_manager.extensions import db

TASK_STATUSES = ("todo", "in_progress", "completed")
TASK_PRIORITIES = ("low", "medium", "high")


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(UTC)


def iso_utc(value: datetime | None) -> str | None:
    """Serialise database timestamps consistently as UTC ISO 8601 strings."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


class Task(db.Model):
    """A prioritised unit of work with status and optional due date."""

    __tablename__ = "tasks"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('todo', 'in_progress', 'completed')",
            name="valid_task_status",
        ),
        db.CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="valid_task_priority",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False, index=True)
    description = db.Column(db.String(1000), nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="todo", index=True)
    priority = db.Column(db.String(10), nullable=False, default="medium", index=True)
    due_date = db.Column(db.Date, nullable=True, index=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    def to_dict(self) -> dict[str, object]:
        """Return a stable public representation of the task."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "completed": self.status == "completed",
            "created_at": iso_utc(self.created_at),
            "updated_at": iso_utc(self.updated_at),
            "completed_at": iso_utc(self.completed_at),
        }
