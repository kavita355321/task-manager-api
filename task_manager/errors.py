"""Consistent JSON errors for expected API failures."""

from typing import Any

from flask import Flask, jsonify
from werkzeug.exceptions import BadRequest, HTTPException, RequestEntityTooLarge


class APIError(Exception):
    """An expected client or service error with an HTTP representation."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
):
    """Build the API's standard error envelope."""
    payload: dict[str, Any] = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), status_code


def register_error_handlers(app: Flask) -> None:
    """Register JSON handlers without leaking stack traces to clients."""

    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        return error_response(
            error.status_code, error.code, error.message, error.details
        )

    @app.errorhandler(BadRequest)
    def handle_bad_json(_error: BadRequest):
        return error_response(400, "invalid_json", "Request body must contain valid JSON.")

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_request(_error: RequestEntityTooLarge):
        return error_response(413, "payload_too_large", "Request body exceeds 1 MB.")

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        code = error.name.lower().replace(" ", "_")
        return error_response(error.code or 500, code, error.description)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled application error", exc_info=error)
        return error_response(500, "internal_error", "An unexpected error occurred.")
