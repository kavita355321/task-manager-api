"""Request validation and normalisation without hidden coercion."""

from datetime import date
from typing import Any

from task_manager.errors import APIError
from task_manager.models import TASK_PRIORITIES, TASK_STATUSES

ALLOWED_FIELDS = {
    "title",
    "description",
    "status",
    "priority",
    "due_date",
    "completed",
}


def validate_task_payload(
    payload: Any,
    *,
    partial: bool = False,
) -> dict[str, Any]:
    """Validate a create/update payload and return normalised values."""
    if not isinstance(payload, dict):
        raise APIError(400, "invalid_payload", "JSON body must be an object.")
    unknown = sorted(set(payload) - ALLOWED_FIELDS)
    if unknown:
        raise APIError(
            400,
            "validation_error",
            "Request contains unsupported fields.",
            {"unknown_fields": unknown},
        )
    if partial and not payload:
        raise APIError(400, "validation_error", "Provide at least one field to update.")

    errors: dict[str, str] = {}
    values: dict[str, Any] = {}

    if "title" in payload:
        if not isinstance(payload["title"], str):
            errors["title"] = "Title must be a string."
        else:
            title = payload["title"].strip()
            if not title:
                errors["title"] = "Title is required."
            elif len(title) > 120:
                errors["title"] = "Title must not exceed 120 characters."
            else:
                values["title"] = title
    elif not partial:
        errors["title"] = "Title is required."

    if "description" in payload:
        if payload["description"] is None:
            values["description"] = ""
        elif not isinstance(payload["description"], str):
            errors["description"] = "Description must be a string or null."
        elif len(payload["description"]) > 1000:
            errors["description"] = "Description must not exceed 1,000 characters."
        else:
            values["description"] = payload["description"].strip()

    if "status" in payload:
        if payload["status"] not in TASK_STATUSES:
            errors["status"] = f"Status must be one of: {', '.join(TASK_STATUSES)}."
        else:
            values["status"] = payload["status"]

    if "priority" in payload:
        if payload["priority"] not in TASK_PRIORITIES:
            errors["priority"] = (
                f"Priority must be one of: {', '.join(TASK_PRIORITIES)}."
            )
        else:
            values["priority"] = payload["priority"]

    if "due_date" in payload:
        if payload["due_date"] is None:
            values["due_date"] = None
        elif not isinstance(payload["due_date"], str):
            errors["due_date"] = "Due date must use YYYY-MM-DD format or null."
        else:
            try:
                values["due_date"] = date.fromisoformat(payload["due_date"])
            except ValueError:
                errors["due_date"] = "Due date must be a valid YYYY-MM-DD date."

    if "completed" in payload:
        if not isinstance(payload["completed"], bool):
            errors["completed"] = "Completed must be true or false."
        else:
            compatibility_status = "completed" if payload["completed"] else "todo"
            if "status" in values and values["status"] != compatibility_status:
                errors["completed"] = "Completed conflicts with the supplied status."
            else:
                values["status"] = compatibility_status

    if errors:
        raise APIError(
            400,
            "validation_error",
            "One or more fields are invalid.",
            errors,
        )
    return values
