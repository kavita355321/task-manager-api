# Task Manager REST API

A RESTful API built with Python and Flask for managing tasks.
Designed using OOP principles, modular architecture, and RESTful design patterns.

## Tech Stack
- Python 3, Flask, SQLAlchemy ORM, SQLite

## API Endpoints
- GET /tasks — retrieve all tasks
- POST /tasks — create a new task
- PUT /tasks/id — update an existing task
- DELETE /tasks/id — delete a task

## Run Locally
1. Create virtual environment: python -m venv venv
2. Activate: venv\Scripts\activate
3. Install dependencies: pip install -r requirements.txt
4. Start server: python app.py
5. API available at http://127.0.0.1:5000