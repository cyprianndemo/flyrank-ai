# Task API 📝 — SQLite Edition

A full **CRUD REST API** for managing to-do tasks, built with **Python + FastAPI + SQLite**.  
Data **persists across server restarts** — no more lost tasks!  
Swagger UI is included at no extra cost — just open `/docs`.

> **W3 · A1 Assignment** — FlyRank AI Backend Training Program  
> *(Continues from W2 · A1 — replaces in-memory list with a real SQLite database)*

---

## What changed from Assignment 1

| Item | Before (W2 · A1) | After (W3 · A1) |
|------|-----------------|-----------------|
| Storage | Python `list` in memory | SQLite file `tasks.db` |
| Data survives restart? | ❌ No | ✅ Yes |
| New dependencies | — | None — `sqlite3` is built into Python |
| API endpoints | same | **identical** |
| Request/response format | same | **identical** |

The client doesn't know the difference. Every URL, request body, and response body is unchanged.

---

## Why SQLite?

- **Zero installation** — SQLite is built into Python's standard library. No server, no configuration.
- **Single file** — the entire database lives in `tasks.db` in the project folder.
- **Perfect for learning** — industry-standard SQL that transfers directly to PostgreSQL/MySQL later.
- **Lightweight** — ideal for single-developer projects, prototypes, and assignments.

---

## Where the database file lives

```
flyrank-ai/
├── main.py       ← API code
├── tasks.db      ← SQLite database (auto-created on first run, NOT in git)
├── requirements.txt
├── .gitignore
└── README.md
```

`tasks.db` is listed in `.gitignore` so it is **not committed to git**.  
When someone clones your repo and runs the server, it is created automatically.

---

## How to install & run

```bash
# 1. Clone the repo
git clone https://github.com/cyprianndemo/flyrank-ai.git
cd flyrank-ai

# 2. Install dependencies (sqlite3 is built-in, only FastAPI + uvicorn needed)
pip install fastapi "uvicorn[standard]"

# 3. Start the server
python -m uvicorn main:app --reload --port 8000
```

On first start the server will:
1. Create `tasks.db` automatically
2. Create the `tasks` table if it doesn't exist
3. Insert 3 seed tasks **only if the table is empty**

Restart as many times as you like — the data stays.

The server starts at **http://localhost:8000**  
Swagger UI is at **http://localhost:8000/docs**

---

## All endpoints (unchanged from Assignment 1)

| Method   | Path            | Status codes        | Description                        |
|----------|-----------------|---------------------|-------------------------------------|
| GET      | `/`             | 200                 | API info (name, version, paths)    |
| GET      | `/health`       | 200                 | Health check — `{"status":"ok"}`   |
| GET      | `/tasks`        | 200                 | List all tasks (filter/search optional) |
| GET      | `/tasks/{id}`   | 200 / 404           | Get one task                       |
| POST     | `/tasks`        | 201 / 400           | Create a task                      |
| PUT      | `/tasks/{id}`   | 200 / 400 / 404     | Update title and/or done           |
| DELETE   | `/tasks/{id}`   | 204 / 404           | Delete a task                      |
| GET      | `/stats`        | 200                 | `{total, done, open}` via SQL COUNT |
| POST     | `/reset`        | 200                 | Restore the 3 seed tasks           |

### Query parameters (filtering & search)

```
GET /tasks?done=true          # WHERE done = 1
GET /tasks?done=false         # WHERE done = 0
GET /tasks?search=milk        # WHERE title LIKE '%milk%'
GET /tasks?done=false&search=API  # combine filters
```

---

## The tasks table schema

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
```

---

## Stage 4 — SQL queries explored manually

Open `tasks.db` with **DB Browser for SQLite** (free download: https://sqlitebrowser.org) and run these:

```sql
-- List every task
SELECT * FROM tasks;

-- Show only completed tasks
SELECT * FROM tasks WHERE done = 1;

-- Count all tasks
SELECT COUNT(*) FROM tasks;

-- Mark every task as completed
UPDATE tasks SET done = 1;

-- Delete all completed tasks
DELETE FROM tasks WHERE done = 1;

-- Search tasks whose title contains "API"
SELECT * FROM tasks WHERE title LIKE '%API%';

-- Get statistics in one query
SELECT
    COUNT(*)                        AS total,
    SUM(done)                       AS done,
    COUNT(*) - SUM(done)            AS open
FROM tasks;
```

After running any of these, call `GET /tasks` and watch the API immediately reflect the changes.

---

## DB Browser for SQLite — screenshot

> Open `tasks.db` in DB Browser for SQLite to view and edit your data visually.

*(Install from https://sqlitebrowser.org/ — free, works on Windows/Mac/Linux)*

![DB Browser for SQLite showing the tasks table with id, title, done, created_at, updated_at columns](./db-screenshot.png)

---

## curl examples

```bash
# List all tasks
curl http://localhost:8000/tasks

# Get one task
curl http://localhost:8000/tasks/1

# Create a task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy milk"}'

# Update a task
curl -X PUT http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"done": true}'

# Delete a task
curl -X DELETE http://localhost:8000/tasks/1

# Filter: only incomplete tasks
curl "http://localhost:8000/tasks?done=false"

# Search by title
curl "http://localhost:8000/tasks?search=API"

# Stats
curl http://localhost:8000/stats
```

---

## Status codes reference

| Code | Meaning      | When                                      |
|------|--------------|-------------------------------------------|
| 200  | OK           | Successful GET or PUT                     |
| 201  | Created      | Successful POST                           |
| 204  | No Content   | Successful DELETE (empty body)            |
| 400  | Bad Request  | Missing/empty title in POST or PUT        |
| 404  | Not Found    | Task ID doesn't exist                     |

---

## Extras implemented

- **SQL Filtering**: `GET /tasks?done=true` — `WHERE done = 1`
- **SQL Search**: `GET /tasks?search=milk` — `WHERE title LIKE '%milk%'`
- **SQL Stats**: `GET /stats` → uses `COUNT()` — no Python arithmetic
- **Timestamps**: Every task has `created_at` and `updated_at` columns
- **Reset**: `POST /reset` → wipes and re-seeds the database

---

## Project structure

```
flyrank-ai/
├── main.py            # All API code — ~280 lines
├── tasks.db           # SQLite database (auto-created, gitignored)
├── requirements.txt   # fastapi + uvicorn
├── .gitignore         # excludes tasks.db
└── README.md
```

---

## Git history

```
Stage 0: create SQLite database
Stage 1: database read endpoints
Stage 2: insert into database
Stage 3: update and delete with SQL
Stage 4: explored SQLite
Stage 5: database documentation
```

---

*Built as W3 · A1 of the FlyRank AI Backend Training Program.*
