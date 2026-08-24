# Async Task Manager REST API

An asynchronous REST API built with **FastAPI**, **SQLAlchemy 2.0 (async)**, and **Pydantic v2**.
Built for **Task 1 (Level 3)** of the Veda Technology Python Programming Internship.

The API manages tasks with full CRUD support, async database access end-to-end, request/response
validation, automated tests, and a Docker setup for running against Postgres.

## 🎯 Objective

Learn asynchronous Python web development and build an API capable of efficiently handling
I/O-bound workloads (like database calls) without blocking the event loop.

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Language |
| FastAPI | Async web framework |
| Pydantic v2 | Request/response validation |
| SQLAlchemy 2.0 (async) | ORM / database toolkit |
| aiosqlite | Async SQLite driver (local dev) |
| asyncpg | Async Postgres driver (Docker) |
| Uvicorn | ASGI server |
| Pytest + httpx | Async test suite |
| Docker / docker-compose | Containerized run with Postgres |

## 📁 Project Structure

```
async-fastapi-rest-api/
│
├── app/
│   ├── main.py              # FastAPI app, startup lifecycle, health check
│   ├── database.py          # Async engine, session, Base, init_db
│   ├── models.py             # SQLAlchemy ORM model (Task)
│   ├── schemas.py            # Pydantic schemas (TaskCreate/Update/Out)
│   ├── crud.py                # Async DB operations (data-access layer)
│   └── routers/
│       └── tasks.py          # CRUD route handlers
│
├── tests/
│   └── test_api.py           # Async integration tests (pytest + httpx)
│
├── requirements.txt
├── README.md
├── .gitignore
├── Dockerfile
└── docker-compose.yml
```

## ⚙️ Option 1: Run Locally (SQLite)

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd async-fastapi-rest-api

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app.main:app --reload
```

The API will be live at `http://127.0.0.1:8000`.

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

A `tasks.db` SQLite file is created automatically on first run — no manual DB setup needed.

## 🐳 Option 2: Run with Docker (Postgres)

Requires Docker and docker-compose installed.

```bash
docker-compose up --build
```

This starts two containers:
- **`api`** — the FastAPI app, on `http://localhost:8000`
- **`db`** — a Postgres 16 database

The app automatically connects to Postgres using the `DATABASE_URL` environment variable set in
`docker-compose.yml`. No code changes are needed to switch between SQLite (local) and Postgres
(Docker) — `app/database.py` reads `DATABASE_URL` from the environment and falls back to SQLite
if it isn't set.

To stop:
```bash
docker-compose down          # stop containers
docker-compose down -v       # also remove the Postgres data volume
```

## 🧪 Running Tests

```bash
pip install -r requirements.txt
pytest -v
```

Tests run against an isolated in-memory SQLite database (a fresh one per test), so they never
touch `tasks.db` and don't require Docker or Postgres to run. All 8 tests cover the health check,
successful CRUD flows, validation failure (missing required field), and the 404 path for a
missing task.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/tasks` | Create a new task |
| GET | `/tasks` | List tasks (`?skip=&limit=` pagination) |
| GET | `/tasks/{task_id}` | Get a single task by ID |
| PATCH | `/tasks/{task_id}` | Partially update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

### Example: Create a task

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn async FastAPI", "description": "Finish task 1", "status": "pending"}'
```

Response:

```json
{
  "title": "Learn async FastAPI",
  "description": "Finish task 1",
  "status": "pending",
  "id": 1,
  "created_at": "2026-08-24T09:00:00",
  "updated_at": "2026-08-24T09:00:00"
}
```

## 🧠 Approach

- **Async everywhere:** every route handler is `async def`, and the data layer uses SQLAlchemy's
  `AsyncSession` — no blocking I/O sits inside an async endpoint.
- **Layered structure:** routes (`routers/tasks.py`) stay thin and only handle HTTP concerns;
  database logic lives in `crud.py`, so it's testable independently of the HTTP layer.
- **Validation:** separate Pydantic schemas for create (`TaskCreate`), partial update
  (`TaskUpdate`), and output (`TaskOut`) — internal fields are never exposed by accident, and
  updates only touch fields the client actually sent.
- **Config via environment:** `DATABASE_URL` is read from the environment with a SQLite fallback,
  so the same codebase runs unmodified against SQLite locally or Postgres in Docker.
- **Startup lifecycle:** tables are created automatically via FastAPI's `lifespan` handler on
  startup — no manual migration step for this task's scope.
- **Tests:** integration tests exercise the full HTTP → route → DB path using `httpx.AsyncClient`
  against an in-memory database, so they're fast, isolated, and safe to run repeatedly.

## ✅ Outcome

All deliverables from the task brief were implemented and verified:

- ✅ Working async REST API
- ✅ Full CRUD endpoints
- ✅ Async database operations (SQLAlchemy async, SQLite locally / Postgres via Docker)
- ✅ Request and response validation (Pydantic)
- ✅ Interactive API documentation (`/docs`, `/redoc`)
- ✅ Automated test suite (8 passing tests)
- ✅ Containerized setup (Dockerfile + docker-compose)

## 💬 Interview Questions — Quick Answers

**What is asynchronous programming?**
A model where a program starts a task (like a network or DB call), moves on to other work while
it waits, and resumes once that task completes — instead of blocking the thread until it finishes.

**What is the difference between async and sync code?**
Sync code executes one operation at a time, blocking the thread until each finishes. Async code
uses an event loop to run many I/O-bound operations concurrently on a single thread, switching to
other work while one operation waits on I/O.

**When should async programming be used?**
For I/O-bound workloads — database queries, API calls, file/network operations — where the program
spends most of its time waiting rather than computing. It's less useful for CPU-bound work, which
benefits more from multiprocessing.

**Why can blocking code be problematic inside an async endpoint?**
A blocking call (e.g. a synchronous DB driver or `time.sleep`) freezes the single event loop
thread, so every other concurrent request also stalls until it finishes — defeating the entire
purpose of using async in the first place.

---

**Author:** Ravipati Venu Madhav
**Track:** Python Programming — Veda Technology Internship
