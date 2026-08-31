# Migration from the original API

The upgraded API is intentionally versioned. Existing endpoint paths change as follows:

| Original | Version 1 |
|---|---|
| `GET /tasks` | `GET /api/v1/tasks` |
| `POST /tasks` | `POST /api/v1/tasks` |
| `PUT /tasks/{id}` | `PUT /api/v1/tasks/{id}` |
| `DELETE /tasks/{id}` | `DELETE /api/v1/tasks/{id}` |
| Not available | `GET /api/v1/tasks/{id}` |
| Not available | `PATCH /api/v1/tasks/{id}` |
| Not available | `GET /api/v1/health` |

The original `completed` boolean is accepted in create and update requests and remains in responses. New integrations should use `status`, which supports `todo`, `in_progress` and `completed`.

The old local database is not included in the repository. Run `flask --app wsgi:app init-db` to initialise the upgraded schema.
