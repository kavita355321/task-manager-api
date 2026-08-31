# API examples

Start the server with `python run.py`, then use the examples below in Command Prompt or PowerShell with `curl.exe`.

## Check readiness

```powershell
curl.exe http://127.0.0.1:5000/api/v1/health
```

## Create a task

```powershell
curl.exe -X POST http://127.0.0.1:5000/api/v1/tasks `
  -H "Content-Type: application/json" `
  -d '{"title":"Prepare weekly report","description":"Summarise delivery metrics","priority":"high","due_date":"2030-01-31"}'
```

## List and filter tasks

```powershell
curl.exe "http://127.0.0.1:5000/api/v1/tasks?status=todo&priority=high&page=1&per_page=10"
curl.exe "http://127.0.0.1:5000/api/v1/tasks?q=report&sort=due_date&order=asc"
curl.exe "http://127.0.0.1:5000/api/v1/tasks?overdue=true"
```

## Retrieve one task

```powershell
curl.exe http://127.0.0.1:5000/api/v1/tasks/1
```

## Update selected fields

```powershell
curl.exe -X PATCH http://127.0.0.1:5000/api/v1/tasks/1 `
  -H "Content-Type: application/json" `
  -d '{"status":"completed"}'
```

## Replace a task

`PUT` resets omitted optional fields to their defaults.

```powershell
curl.exe -X PUT http://127.0.0.1:5000/api/v1/tasks/1 `
  -H "Content-Type: application/json" `
  -d '{"title":"Updated report task","priority":"medium"}'
```

## Delete a task

```powershell
curl.exe -X DELETE http://127.0.0.1:5000/api/v1/tasks/1
```

Successful deletion returns HTTP `204 No Content`.

## Validation-error example

Request:

```json
{
  "title": "",
  "priority": "urgent"
}
```

Response:

```json
{
  "error": {
    "code": "validation_error",
    "message": "One or more fields are invalid.",
    "details": {
      "title": "Title is required.",
      "priority": "Priority must be one of: low, medium, high."
    }
  }
}
```
