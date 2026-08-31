"""Versioned HTTP routes for task lifecycle operations."""

from datetime import date

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import or_, text
from sqlalchemy.exc import SQLAlchemyError

from task_manager.errors import APIError
from task_manager.extensions import db
from task_manager.models import TASK_PRIORITIES, TASK_STATUSES, Task, utc_now
from task_manager.validation import validate_task_payload

api = Blueprint("api", __name__, url_prefix="/api/v1")


def get_task_or_404(task_id: int) -> Task:
    """Resolve a task without relying on HTML-oriented Flask helpers."""
    task = db.session.get(Task, task_id)
    if task is None:
        raise APIError(404, "task_not_found", f"Task {task_id} was not found.")
    return task


def commit_changes() -> None:
    """Commit a transaction and return a safe service error on failure."""
    try:
        db.session.commit()
    except SQLAlchemyError as error:
        db.session.rollback()
        current_app.logger.exception("Database transaction failed", exc_info=error)
        raise APIError(500, "database_error", "The database operation failed.") from error


def positive_integer(name: str, default: int, maximum: int | None = None) -> int:
    """Validate a positive integer query parameter."""
    raw = request.args.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as error:
        raise APIError(400, "invalid_query", f"{name} must be a positive integer.") from error
    if value < 1 or (maximum is not None and value > maximum):
        limit = f" between 1 and {maximum}" if maximum else " greater than zero"
        raise APIError(400, "invalid_query", f"{name} must be{limit}.")
    return value


def update_completion_timestamp(task: Task, previous_status: str | None = None) -> None:
    """Set or clear completion time when a status transition occurs."""
    if task.status == "completed" and previous_status != "completed":
        task.completed_at = utc_now()
    elif task.status != "completed":
        task.completed_at = None


@api.get("")
def api_index():
    """Describe the versioned service and its discovery endpoints."""
    return jsonify(
        {
            "service": "task-manager-api",
            "version": current_app.config["API_VERSION"],
            "health": "/api/v1/health",
            "tasks": "/api/v1/tasks",
            "documentation": "docs/openapi.yaml",
        }
    )


@api.get("/health")
def health_check():
    """Report service and database readiness."""
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return jsonify({"status": "degraded", "database": "unavailable"}), 503
    return jsonify(
        {
            "status": "ok",
            "database": "available",
            "service": "task-manager-api",
            "version": current_app.config["API_VERSION"],
        }
    )


@api.get("/tasks")
def list_tasks():
    """List tasks with filtering, search, sorting and pagination."""
    page = positive_integer("page", 1)
    per_page = positive_integer("per_page", 20, maximum=100)
    status = request.args.get("status")
    priority = request.args.get("priority")
    search = request.args.get("q", "").strip()
    overdue = request.args.get("overdue")
    sort = request.args.get("sort", "created_at")
    order = request.args.get("order", "desc")

    if status and status not in TASK_STATUSES:
        raise APIError(400, "invalid_query", "Invalid status filter.")
    if priority and priority not in TASK_PRIORITIES:
        raise APIError(400, "invalid_query", "Invalid priority filter.")
    if len(search) > 100:
        raise APIError(400, "invalid_query", "q must not exceed 100 characters.")
    if overdue not in (None, "true", "false"):
        raise APIError(400, "invalid_query", "overdue must be true or false.")
    sortable = {
        "id": Task.id,
        "title": Task.title,
        "due_date": Task.due_date,
        "created_at": Task.created_at,
        "updated_at": Task.updated_at,
    }
    if sort not in sortable:
        raise APIError(400, "invalid_query", "Invalid sort field.")
    if order not in ("asc", "desc"):
        raise APIError(400, "invalid_query", "order must be asc or desc.")

    query = db.select(Task)
    if status:
        query = query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)
    if search:
        query = query.where(
            or_(
                Task.title.contains(search, autoescape=True),
                Task.description.contains(search, autoescape=True),
            )
        )
    if overdue == "true":
        query = query.where(Task.due_date < date.today(), Task.status != "completed")
    elif overdue == "false":
        query = query.where(
            or_(Task.due_date.is_(None), Task.due_date >= date.today(), Task.status == "completed")
        )
    sort_column = sortable[sort]
    query = query.order_by(sort_column.asc() if order == "asc" else sort_column.desc())
    pagination = db.paginate(query, page=page, per_page=per_page, error_out=False)
    return jsonify(
        {
            "data": [task.to_dict() for task in pagination.items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total_items": pagination.total,
                "total_pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_previous": pagination.has_prev,
            },
        }
    )


@api.get("/tasks/<int:task_id>")
def get_task(task_id: int):
    """Return one task by identifier."""
    return jsonify({"data": get_task_or_404(task_id).to_dict()})


@api.post("/tasks")
def create_task():
    """Create a validated task resource."""
    values = validate_task_payload(request.get_json(silent=False), partial=False)
    task = Task(
        title=values["title"],
        description=values.get("description", ""),
        status=values.get("status", "todo"),
        priority=values.get("priority", "medium"),
        due_date=values.get("due_date"),
    )
    update_completion_timestamp(task)
    db.session.add(task)
    commit_changes()
    return jsonify({"data": task.to_dict()}), 201


@api.put("/tasks/<int:task_id>")
def replace_task(task_id: int):
    """Replace all client-editable fields on an existing task."""
    task = get_task_or_404(task_id)
    values = validate_task_payload(request.get_json(silent=False), partial=False)
    previous_status = task.status
    task.title = values["title"]
    task.description = values.get("description", "")
    task.status = values.get("status", "todo")
    task.priority = values.get("priority", "medium")
    task.due_date = values.get("due_date")
    update_completion_timestamp(task, previous_status)
    commit_changes()
    return jsonify({"data": task.to_dict()})


@api.patch("/tasks/<int:task_id>")
def update_task(task_id: int):
    """Update only the supplied task fields."""
    task = get_task_or_404(task_id)
    values = validate_task_payload(request.get_json(silent=False), partial=True)
    previous_status = task.status
    for field, value in values.items():
        setattr(task, field, value)
    update_completion_timestamp(task, previous_status)
    commit_changes()
    return jsonify({"data": task.to_dict()})


@api.delete("/tasks/<int:task_id>")
def delete_task(task_id: int):
    """Permanently delete one task."""
    task = get_task_or_404(task_id)
    db.session.delete(task)
    commit_changes()
    return "", 204
