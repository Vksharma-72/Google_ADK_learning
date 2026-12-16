# FastAPI Todo App

A lightweight todo manager built with FastAPI, SQLite (`sqlite3`), and a plain JavaScript interface. Todos persist in a local SQLite database. The UI is served at `/` and supports creating todos, viewing them, toggling completion, and deleting them. Completed items are displayed with a strikethrough.

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/todos` | List all todos |
| `POST` | `/todos` | Create a todo with `title`, `description`, and optional `completed` (defaults to `false`) |
| `GET` | `/todos/{todo_id}` | Get one todo |
| `PUT` / `PATCH` | `/todos/{todo_id}` | Update provided todo fields |
| `PATCH` | `/todos/{todo_id}/toggle` | Flip the todo's completed status |
| `DELETE` | `/todos/{todo_id}` | Delete a todo |
| `GET` | `/` | Serve the web interface |

Requests for missing todo IDs return `404 Not Found`.

## Setup

Requires Python 3.10 or newer. From the project directory, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

The database uses the `DB_PATH` environment variable if set; otherwise it is stored in `todos.db` alongside `app.py`.

## Run the app

```bash
uvicorn app:app --reload
```

Open <http://127.0.0.1:8000> in a browser. API documentation is available at <http://127.0.0.1:8000/docs>.

## Run tests

```bash
pytest -q
```

Tests use a separate SQLite database in pytest's temporary directory for each test and do not write to `todos.db`.
