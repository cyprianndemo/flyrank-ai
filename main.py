"""
Task API — W3 · A1 Assignment: SQLite Database Edition
Built with FastAPI + Python's built-in sqlite3 module.

Stages implemented:
  Stage 0: Create SQLite database (tasks.db) with seed data
  Stage 1: Read from database  (GET /tasks, GET /tasks/{id})
  Stage 2: Insert into database (POST /tasks)
  Stage 3: Update and delete with SQL (PUT, DELETE)
  Stage 4: Explored SQLite (manual queries documented in README)
  Stage 5: Database documentation in README
  Extras : Filtering, Search (SQL LIKE), Stats (SQL COUNT), Reset, Timestamps
"""

import sqlite3
import os
from contextlib import contextmanager
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, field_validator
from typing import Optional

# ---------------------------------------------------------------------------
# Stage 0 — Database setup
# ---------------------------------------------------------------------------

DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")

SEED_TASKS = [
    {"title": "Learn FastAPI basics",    "done": True},
    {"title": "Build the CRUD API",      "done": False},
    {"title": "Push everything to GitHub","done": False},
]


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with row_factory so rows behave like dicts."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us do row["id"] instead of row[0]
    return conn


@contextmanager
def db():
    """Context manager: open → yield → commit/rollback → close."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """
    Stage 0: Create the tasks table if it does not exist.
    Insert the three seed tasks only if the table is currently empty.
    """
    with db() as conn:
        # Stage 0 — create table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT    NOT NULL,
                done       INTEGER NOT NULL DEFAULT 0,
                created_at TEXT    NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT    NOT NULL DEFAULT (datetime('now'))
            )
            """
        )

        # Stage 0 — seed only when the table is empty
        count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO tasks (title, done) VALUES (:title, :done)",
                SEED_TASKS,
            )


# ---------------------------------------------------------------------------
# Stage 0 & 5 — App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Task API",
    version="2.0",
    description=(
        "A CRUD API for managing to-do tasks backed by **SQLite**. "
        "Built with FastAPI as part of W3 · A1 — FlyRank AI Backend Training. "
        "Data persists across server restarts."
    ),
)

# Create/seed the database the moment the module loads
init_db()


# ---------------------------------------------------------------------------
# Pydantic models — request bodies
# ---------------------------------------------------------------------------

class TaskCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("title must not be empty")
        return v.strip()


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done:  Optional[bool] = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("title must not be empty")
        return v.strip() if v else v


def _row_to_dict(row: sqlite3.Row) -> dict:
    """Convert a sqlite3.Row to a plain dict."""
    return dict(row)


def _find_or_404(conn: sqlite3.Connection, task_id: int) -> dict:
    """Return one task dict or raise 404."""
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail={"error": "Task not found"})
    return _row_to_dict(row)


# ---------------------------------------------------------------------------
# Meta endpoints
# ---------------------------------------------------------------------------

@app.get(
    "/",
    summary="API info",
    description="Returns name, version, and available endpoint paths.",
    tags=["Meta"],
)
def root():
    """Describe this API."""
    return {
        "name": "Task API",
        "version": "2.0",
        "storage": "SQLite (tasks.db)",
        "endpoints": ["/tasks", "/tasks/{id}", "/health", "/stats", "/reset"],
    }


@app.get(
    "/health",
    summary="Health check",
    description="Returns `{'status': 'ok'}`. Used by load balancers and monitoring tools.",
    tags=["Meta"],
)
def health():
    """Server liveness probe."""
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Stage 1 — Read endpoints (SQL SELECT)
# ---------------------------------------------------------------------------

@app.get(
    "/tasks",
    summary="List all tasks",
    description=(
        "Returns all tasks from the SQLite database. "
        "Optional: `done` (true/false) filter, `search` title substring (SQL LIKE)."
    ),
    tags=["Tasks"],
)
def list_tasks(
    done:   Optional[bool] = Query(default=None, description="Filter by completion status"),
    search: Optional[str]  = Query(default=None, description="Filter tasks whose title contains this string"),
):
    """
    Stage 1 + Extras: Read tasks with optional SQL filtering.

    - **done=true** — WHERE done = 1
    - **done=false** — WHERE done = 0
    - **search=milk** — WHERE title LIKE '%milk%'
    """
    sql    = "SELECT * FROM tasks"
    params: list = []
    clauses: list[str] = []

    if done is not None:
        clauses.append("done = ?")
        params.append(1 if done else 0)
    if search:
        clauses.append("title LIKE ?")
        params.append(f"%{search}%")

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += " ORDER BY id"

    with db() as conn:
        rows = conn.execute(sql, params).fetchall()

    return [_row_to_dict(r) for r in rows]


@app.get(
    "/tasks/{task_id}",
    summary="Get a single task",
    description="Returns one task by its numeric ID. Returns 404 if not found.",
    tags=["Tasks"],
)
def get_task(task_id: int):
    """Stage 1: Retrieve a task by ID."""
    with db() as conn:
        return _find_or_404(conn, task_id)


# ---------------------------------------------------------------------------
# Stage 2 — Create endpoint (SQL INSERT)
# ---------------------------------------------------------------------------

@app.post(
    "/tasks",
    status_code=201,
    summary="Create a new task",
    description=(
        "Inserts a new row into the database. "
        "Returns 400 if `title` is missing or blank."
    ),
    tags=["Tasks"],
)
def create_task(payload: TaskCreate):
    """Stage 2: INSERT a new task — returns the created object with status 201."""
    with db() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (payload.title, 0),
        )
        new_id = cursor.lastrowid
        return _find_or_404(conn, new_id)


# ---------------------------------------------------------------------------
# Stage 3 — Update and Delete endpoints (SQL UPDATE / DELETE)
# ---------------------------------------------------------------------------

@app.put(
    "/tasks/{task_id}",
    summary="Update a task",
    description=(
        "Updates `title` and/or `done` for an existing task using SQL UPDATE. "
        "Returns 404 for unknown IDs, 400 for invalid bodies."
    ),
    tags=["Tasks"],
)
def update_task(task_id: int, payload: TaskUpdate):
    """Stage 3: Partially update a task (title and/or done) via SQL UPDATE."""
    if payload.title is None and payload.done is None:
        raise HTTPException(
            status_code=400,
            detail="Request body must include at least one of: title, done",
        )

    with db() as conn:
        # Make sure the task exists first
        _find_or_404(conn, task_id)

        set_clauses: list[str] = ["updated_at = datetime('now')"]
        params: list = []

        if payload.title is not None:
            set_clauses.append("title = ?")
            params.append(payload.title)
        if payload.done is not None:
            set_clauses.append("done = ?")
            params.append(1 if payload.done else 0)

        params.append(task_id)
        conn.execute(
            f"UPDATE tasks SET {', '.join(set_clauses)} WHERE id = ?",
            params,
        )

        return _find_or_404(conn, task_id)


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Removes a task permanently from the database. Returns 204 on success, 404 if not found.",
    tags=["Tasks"],
)
def delete_task(task_id: int):
    """Stage 3: DELETE a task by ID — returns 204 No Content."""
    with db() as conn:
        _find_or_404(conn, task_id)           # raises 404 if missing
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return None


# ---------------------------------------------------------------------------
# Extras — Stats (SQL COUNT), Reset
# ---------------------------------------------------------------------------

@app.get(
    "/stats",
    summary="Task statistics",
    description="Returns total, done, and open task counts using SQL COUNT().",
    tags=["Extras"],
)
def get_stats():
    """Extras: Aggregate counts using SQL COUNT() — no Python counting needed."""
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        done  = conn.execute("SELECT COUNT(*) FROM tasks WHERE done = 1").fetchone()[0]
    return {
        "total": total,
        "done":  done,
        "open":  total - done,
    }


@app.post(
    "/reset",
    summary="Reset to seed data",
    description="Wipes all tasks and re-inserts the original 3 seed tasks. Useful for demos.",
    tags=["Extras"],
)
def reset_tasks():
    """Restore the 3 seed tasks (deletes everything first, then re-inserts)."""
    with db() as conn:
        conn.execute("DELETE FROM tasks")
        conn.executemany(
            "INSERT INTO tasks (title, done) VALUES (:title, :done)",
            SEED_TASKS,
        )
        rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return {"message": "Tasks reset to seed data", "tasks": [_row_to_dict(r) for r in rows]}
