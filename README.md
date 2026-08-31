# Task Manager REST API

[![API tests](https://github.com/kavita355321/task-manager-api/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kavita355321/task-manager-api/actions/workflows/python-tests.yml)

A versioned, production-style REST API for managing prioritised tasks. Built with Flask and SQLAlchemy, the project demonstrates application-factory architecture, strict request validation, searchable and paginated resources, lifecycle timestamps, consistent JSON errors, automated tests and environment-based configuration.

## Problem

The original project supported basic create, list, update and delete operations, but it lacked individual retrieval, robust validation, API versioning, filtering, pagination, safe configuration, consistent error responses and automated proof that endpoints worked correctly.

## Solution

The upgraded API manages the complete task lifecycle through `/api/v1`:

- Create, retrieve, replace, partially update and delete tasks.
- Track `todo`, `in_progress` and `completed` states.
- Assign low, medium or high priority and optional due dates.
- Search titles/descriptions and filter by status, priority or overdue state.
- Sort approved fields and paginate up to 100 records per request.
- Record created, updated and completed timestamps automatically.
- Preserve backward compatibility with the original `completed` boolean.
- Return stable JSON error codes without exposing stack traces or database details.

## Quality proof

- **29 automated tests** covering CRUD, validation, filtering, pagination, task lifecycle, CLI and configuration.
- **More than 96% source coverage**, enforced at a 90% minimum in CI.
- Ruff linting runs on source and tests.
- GitHub Actions validates every push and pull request using Python 3.11.
- An OpenAPI 3.1 specification documents the public contract.

## Architecture

```mermaid
flowchart LR
    A[Client] --> B[Flask API v1]
    B --> C[Validation]
    C --> D[SQLAlchemy]
    D --> E[(SQLite or PostgreSQL)]
    B --> F[JSON response]
    C --> G[Structured JSON error]
```

The application-factory pattern separates configuration, extensions, routes, validation and models. See [architecture decisions](docs/ARCHITECTURE.md) for the design rationale.

## Task representation

```json
{
  "id": 1,
  "title": "Prepare weekly report",
  "description": "Summarise delivery metrics",
  "status": "in_progress",
  "priority": "high",
  "due_date": "2030-01-31",
  "completed": false,
  "created_at": "2026-08-31T12:00:00Z",
  "updated_at": "2026-08-31T12:05:00Z",
  "completed_at": null
}
```

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1` | Discover the service and routes |
| `GET` | `/api/v1/health` | Check application and database readiness |
| `GET` | `/api/v1/tasks` | List, filter, search, sort and paginate tasks |
| `POST` | `/api/v1/tasks` | Create a task |
| `GET` | `/api/v1/tasks/{id}` | Retrieve one task |
| `PUT` | `/api/v1/tasks/{id}` | Replace all editable fields |
| `PATCH` | `/api/v1/tasks/{id}` | Update selected fields |
| `DELETE` | `/api/v1/tasks/{id}` | Delete a task |

### List parameters

```text
page=1
per_page=20
status=todo|in_progress|completed
priority=low|medium|high
q=search text
overdue=true|false
sort=id|title|due_date|created_at|updated_at
order=asc|desc
```

Full request examples are available in [API examples](docs/API_EXAMPLES.md), and the machine-readable contract is in [OpenAPI specification](docs/openapi.yaml).

## Run locally on Windows

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
copy .env.example .env
python run.py
```

The API runs at `http://127.0.0.1:5000/api/v1`.

Check it from another terminal:

```powershell
curl.exe http://127.0.0.1:5000/api/v1/health
```

## Run quality checks

```powershell
python -m ruff check .
python -m pytest --cov=task_manager --cov-report=term-missing --cov-fail-under=90
```

## Database commands

```powershell
flask --app wsgi:app init-db
flask --app wsgi:app seed-demo-data
```

The default SQLite database is created inside Flask's ignored `instance` directory. Set `DATABASE_URL` to use another SQLAlchemy-compatible database.

## Project structure

```text
.
├── task_manager/
│   ├── __init__.py          # Application factory
│   ├── cli.py               # Database commands
│   ├── config.py            # Environment configuration
│   ├── errors.py            # JSON error contract
│   ├── extensions.py        # SQLAlchemy instance
│   ├── models.py            # Task model and constraints
│   ├── routes.py            # Versioned endpoints
│   └── validation.py        # Payload validation
├── tests/                   # Isolated API tests
├── docs/                    # OpenAPI, examples and decisions
├── run.py                   # Local server
├── wsgi.py                  # Production entry point
├── Procfile                 # Gunicorn process command
├── requirements.txt         # Runtime dependencies
└── requirements-dev.txt     # Test and lint dependencies
```

## Security and reliability controls

- Environment variables separate runtime configuration from code.
- `.env`, local databases, logs, caches and virtual environments are excluded.
- `.env.example` contains placeholders only.
- Debug mode is disabled unless explicitly enabled locally.
- Request bodies are limited to 1 MB.
- Unknown input fields and invalid data types are rejected.
- Sort fields use an allow-list; user input is not interpolated into SQL.
- Failed database writes are rolled back.
- Clients receive generic internal errors rather than stack traces.

This project does not include authentication because it demonstrates a single-service task resource rather than a multi-user product. Authentication, ownership and rate limiting would be required before exposing it as a public multi-user service.

## Deployment

The included `Procfile` starts the WSGI application with Gunicorn:

```text
web: gunicorn wsgi:app
```

For deployment, set a strong `SECRET_KEY` and production `DATABASE_URL`; never commit the real values. The API supports modern `postgresql://` URLs and normalises legacy `postgres://` provider URLs.

## Documentation

- [API examples](docs/API_EXAMPLES.md)
- [OpenAPI 3.1 specification](docs/openapi.yaml)
- [Architecture and engineering decisions](docs/ARCHITECTURE.md)
- [Migration from the original API](docs/MIGRATION.md)

## Author

**Kavita** — Data Analyst & Web Developer  
[GitHub profile](https://github.com/kavita355321)

