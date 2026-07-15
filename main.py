"""
Task API - A full CRUD API for managing to-do tasks.
Built with FastAPI (Python) — W2 · A1 Assignment.

Stages implemented:
  Stage 0: Hello server
  Stage 1: Root + Health endpoints
  Stage 2: Read (list + single task)
  Stage 3: Create (POST with validation)
  Stage 4: Update (PUT) + Delete (DELETE)
  Stage 5: Swagger UI (built-in via FastAPI at /docs)
  Extras : Filtering, Search, Stats, Reset, Mortality experiment note
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, field_validator
from typing import Optional, List
import copy

# ---------------------------------------------------------------------------
# Stage 0 & 5 — App setup (FastAPI generates Swagger UI at /docs for free)
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Task API",
    version="1.0",
    description=(
        "A simple in-memory CRUD API for managing to-do tasks. "
        "Built with FastAPI as part of W2 · A1 — FlyRank AI Backend Training."
    ),
)

# ---------------------------------------------------------------------------
# Stage 2 — In-memory "database" (a plain Python list)
# ---------------------------------------------------------------------------

SEED_TASKS = [
    {"id": 1, "title": "Learn FastAPI basics",    "done": True},
    {"id": 2, "title": "Build the CRUD API",       "done": False},
    {"id": 3, "title": "Push everything to GitHub","done": False},
]

# Working copy — mutated by POST/PUT/DELETE
tasks: List[dict] = copy.deepcopy(SEED_TASKS)

# Auto-incrementing id counter
next_id: int = len(SEED_TASKS) + 1


def _find_task(task_id: int) -> dict:
    """Return a task dict or raise 404."""
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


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


# ---------------------------------------------------------------------------
# Stage 1 — Root and Health endpoints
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
        "version": "1.0",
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
# Stage 2 — Read endpoints
# ---------------------------------------------------------------------------

@app.get(
    "/tasks",
    summary="List all tasks",
    description=(
        "Returns all tasks. "
        "Optional query parameters: `done` (true/false) to filter by status, "
        "`search` to filter by title substring."
    ),
    tags=["Tasks"],
)
def list_tasks(
    done:   Optional[bool] = Query(default=None, description="Filter by completion status"),
    search: Optional[str]  = Query(default=None, description="Filter tasks whose title contains this string"),
):
    """
    Get all tasks with optional filtering.

    - **done=true** — only completed tasks
    - **done=false** — only open tasks
    - **search=milk** — only tasks whose title contains "milk" (case-insensitive)
    """
    result = tasks
    if done is not None:
        result = [t for t in result if t["done"] == done]
    if search:
        result = [t for t in result if search.lower() in t["title"].lower()]
    return result


@app.get(
    "/tasks/{task_id}",
    summary="Get a single task",
    description="Returns one task by its numeric ID. Returns 404 if the task does not exist.",
    tags=["Tasks"],
)
def get_task(task_id: int):
    """Retrieve a task by ID."""
    return _find_task(task_id)


# ---------------------------------------------------------------------------
# Stage 3 — Create endpoint
# ---------------------------------------------------------------------------

@app.post(
    "/tasks",
    status_code=201,
    summary="Create a new task",
    description=(
        "Creates a task with the given `title`. "
        "The server assigns the ID and sets `done` to `false`. "
        "Returns 400 if `title` is missing or blank."
    ),
    tags=["Tasks"],
)
def create_task(payload: TaskCreate):
    """Create a task — returns the created object with status 201."""
    global next_id
    new_task = {"id": next_id, "title": payload.title, "done": False}
    tasks.append(new_task)
    next_id += 1
    return new_task


# ---------------------------------------------------------------------------
# Stage 4 — Update and Delete endpoints
# ---------------------------------------------------------------------------

@app.put(
    "/tasks/{task_id}",
    summary="Update a task",
    description=(
        "Updates the `title` and/or `done` field of an existing task. "
        "Returns 404 for unknown IDs, 400 for invalid bodies."
    ),
    tags=["Tasks"],
)
def update_task(task_id: int, payload: TaskUpdate):
    """Partially update a task (title and/or done)."""
    task = _find_task(task_id)

    if payload.title is None and payload.done is None:
        raise HTTPException(
            status_code=400,
            detail="Request body must include at least one of: title, done",
        )

    if payload.title is not None:
        task["title"] = payload.title
    if payload.done is not None:
        task["done"] = payload.done

    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Removes a task permanently. Returns 204 (no body) on success, 404 if not found.",
    tags=["Tasks"],
)
def delete_task(task_id: int):
    """Delete a task by ID — returns 204 No Content."""
    task = _find_task(task_id)
    tasks.remove(task)
    return None


# ---------------------------------------------------------------------------
# Extras — Stats, Reset
# ---------------------------------------------------------------------------

@app.get(
    "/stats",
    summary="Task statistics",
    description="Returns total, done, and open task counts.",
    tags=["Extras"],
)
def get_stats():
    """Aggregate counts across all tasks."""
    done_count = sum(1 for t in tasks if t["done"])
    return {
        "total": len(tasks),
        "done":  done_count,
        "open":  len(tasks) - done_count,
    }


@app.post(
    "/reset",
    summary="Reset to seed data",
    description="Restores the original 3 seed tasks. Useful for demos.",
    tags=["Extras"],
)
def reset_tasks():
    """Restore the 3 seed tasks (wipes any changes)."""
    global tasks, next_id
    tasks   = copy.deepcopy(SEED_TASKS)
    next_id = len(SEED_TASKS) + 1
    return {"message": "Tasks reset to seed data", "tasks": tasks}
