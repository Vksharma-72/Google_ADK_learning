import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()


@app.get("/", include_in_schema=False)
def read_index() -> FileResponse:
    index_path = Path(__file__).parent / "static" / "index.html"
    return FileResponse(index_path, media_type="text/html")


class TodoCreate(BaseModel):
    title: str
    description: str
    completed: bool = False


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None


class Todo(TodoCreate):
    id: int


@contextmanager
def _database() -> Iterator[sqlite3.Connection]:
    configured_path = os.environ.get("DB_PATH")
    database_path = configured_path or str(Path(__file__).parent / "todos.db")
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )"""
        )
        connection.commit()
        yield connection
        connection.commit()
    finally:
        connection.close()


def _todo_from_row(row: sqlite3.Row) -> Todo:
    return Todo(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )


@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(todo: TodoCreate) -> Todo:
    with _database() as connection:
        cursor = connection.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
            (todo.title, todo.description, int(todo.completed)),
        )
        row = connection.execute(
            "SELECT * FROM todos WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return _todo_from_row(row)


@app.get("/todos", response_model=list[Todo])
def list_todos() -> list[Todo]:
    with _database() as connection:
        rows = connection.execute("SELECT * FROM todos ORDER BY id").fetchall()
        return [_todo_from_row(row) for row in rows]


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int) -> Todo:
    with _database() as connection:
        row = connection.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Todo not found")
        return _todo_from_row(row)


@app.put("/todos/{todo_id}", response_model=Todo)
@app.patch("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, updates: TodoUpdate) -> Todo:
    changes = {
        key: value
        for key, value in updates.dict(exclude_unset=True).items()
        if value is not None
    }
    with _database() as connection:
        exists = connection.execute(
            "SELECT id FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if exists is None:
            raise HTTPException(status_code=404, detail="Todo not found")
        if changes:
            assignments = ", ".join(f"{key} = ?" for key in changes)
            values = [int(value) if key == "completed" else value for key, value in changes.items()]
            connection.execute(
                f"UPDATE todos SET {assignments} WHERE id = ?", (*values, todo_id)
            )
        row = connection.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        return _todo_from_row(row)


@app.patch("/todos/{todo_id}/toggle", response_model=Todo)
def toggle_todo(todo_id: int) -> Todo:
    with _database() as connection:
        cursor = connection.execute(
            "UPDATE todos SET completed = 1 - completed WHERE id = ?", (todo_id,)
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")
        row = connection.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        return _todo_from_row(row)


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int) -> None:
    with _database() as connection:
        cursor = connection.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")
