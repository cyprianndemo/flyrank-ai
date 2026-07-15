# Task API 📝

A full **CRUD REST API** for managing to-do tasks, built with **Python + FastAPI**.  
Swagger UI is included at no extra cost — just open `/docs`.

> **W2 · A1 Assignment** — FlyRank AI Backend Training Program

---

## What this is

A server that stores tasks in memory and lets any client (browser, curl, Swagger UI, mobile app) perform the four CRUD operations:

| Operation | HTTP Method | Endpoint          | Meaning                     |
|-----------|-------------|-------------------|-----------------------------|
| Create    | POST        | `/tasks`          | Add a new task              |
| Read      | GET         | `/tasks`          | List all tasks              |
| Read      | GET         | `/tasks/{id}`     | Get one task by ID          |
| Update    | PUT         | `/tasks/{id}`     | Change a task's title/done  |
| Delete    | DELETE      | `/tasks/{id}`     | Remove a task               |

---

## How to install & run

```bash
# 1. Clone the repo
git clone https://github.com/cyprianndemo/flyrank-ai.git
cd flyrank-ai

# 2. Install dependencies (one command)
pip install fastapi "uvicorn[standard]"

# 3. Start the server
python -m uvicorn main:app --reload --port 8000
```

The server starts at **http://localhost:8000**  
Swagger UI is at **http://localhost:8000/docs**

---

## All endpoints

| Method   | Path            | Status codes        | Description                        |
|----------|-----------------|---------------------|------------------------------------|
| GET      | `/`             | 200                 | API info (name, version, paths)    |
| GET      | `/health`       | 200                 | Health check — `{"status":"ok"}`   |
| GET      | `/tasks`        | 200                 | List all tasks (filter/search optional) |
| GET      | `/tasks/{id}`   | 200 / 404           | Get one task                       |
| POST     | `/tasks`        | 201 / 400           | Create a task                      |
| PUT      | `/tasks/{id}`   | 200 / 400 / 404     | Update title and/or done           |
| DELETE   | `/tasks/{id}`   | 204 / 404           | Delete a task                      |
| GET      | `/stats`        | 200                 | `{total, done, open}` counts       |
| POST     | `/reset`        | 200                 | Restore the 3 seed tasks           |

### Query parameters (filtering & search)

```
GET /tasks?done=true          # only completed tasks
GET /tasks?done=false         # only open tasks
GET /tasks?search=milk        # tasks whose title contains "milk"
GET /tasks?done=false&search=API  # combine filters
```

---

## curl -i output (Stage 2 checkpoint)

```
$ curl -i http://localhost:8000/tasks/1
HTTP/1.1 200 OK
content-type: application/json
content-length: 55

{"id":1,"title":"Learn FastAPI basics","done":true}
```

```
$ curl -i http://localhost:8000/tasks/99
HTTP/1.1 404 Not Found
content-type: application/json

{"detail":"Task 99 not found"}
```

```
$ curl -i -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy milk"}'
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

```
$ curl -i -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{}'
HTTP/1.1 422 Unprocessable Entity
```

---

## Swagger UI screenshot

> Open http://localhost:8000/docs to see the live interactive documentation.

![Swagger UI showing all task endpoints with Try it out buttons](./swagger-screenshot.png)

*(Screenshot taken via Swagger UI — full CRUD cycle tested via "Try it out")*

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

- **Filtering**: `GET /tasks?done=true` — only done tasks
- **Search**: `GET /tasks?search=milk` — title substring match
- **Stats**: `GET /stats` → `{"total": 3, "done": 1, "open": 2}`
- **Reset**: `POST /reset` → restores the 3 seed tasks (great for demos)

---

## The mortality experiment 🔬

After creating tasks, if you restart the server and `GET /tasks`, you get back only the original 3 seed tasks — any new tasks you created are gone forever.

**Why?** Because tasks live in a Python `list` (a variable in memory). When the process stops, the operating system reclaims that memory. There is no file, no database, nothing on disk — so there's nothing to read back.

**This is why databases exist.** Next week we'll connect to a real database (PostgreSQL) that stores data on disk and survives restarts. The API code barely changes — only where the data lives does.

---

## Git history

```
Stage 0: hello server
Stage 1: root and health endpoints
Stage 2: read endpoints with 404
Stage 3: create with validation
Stage 4: full CRUD
Stage 5: Swagger UI
Stage 6: publish and docs
```

---

## Project structure

```
flyrank-ai/
├── main.py            # All API code — ~180 lines
├── requirements.txt   # fastapi + uvicorn
├── .gitignore
└── README.md
```

---

*Built as W2 · A1 of the FlyRank AI Backend Training Program.*
