# Architecture and engineering decisions

## Application factory

`create_app()` builds isolated Flask instances, which makes test configuration independent from local and deployed environments. Extensions are initialised without binding them to a global application at import time.

## API versioning

All public routes use `/api/v1`. This allows a future incompatible version to be introduced without silently changing existing client behaviour.

## Data model

The task model stores title, description, status, priority, due date and lifecycle timestamps. Database constraints restrict status and priority even if application validation is bypassed.

## Request flow

```mermaid
flowchart LR
    A[API client] --> B[Versioned route]
    B --> C[Validation]
    C --> D[SQLAlchemy]
    D --> E[(Database)]
    B --> F[JSON response]
    C --> G[Structured error]
```

## Validation

The API rejects unknown fields, invalid enums, malformed dates, incorrect types and excessive text lengths. It does not silently coerce strings to booleans or numbers. The original `completed` boolean remains available as a deprecated compatibility alias for `status`.

## Query safety

Filtering and search use SQLAlchemy expressions. Sort fields are selected from an explicit mapping rather than interpolated from user input. Pagination is limited to 100 records per request.

## Transaction safety

Failed database writes are rolled back. Clients receive a stable error code without database details or stack traces.

## Configuration and secrets

Runtime values come from environment variables. `.env.example` contains placeholders only; `.env`, local databases, virtual environments, logs and caches are ignored. Debug mode is disabled unless explicitly enabled for local development.

## Testing strategy

Tests use an isolated in-memory SQLite database. They cover CRUD operations, lifecycle timestamps, compatibility behaviour, filtering, search, sorting, pagination, overdue logic, validation, malformed JSON, HTTP errors, CLI commands and environment configuration.

