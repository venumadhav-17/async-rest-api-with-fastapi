"""
Async Task Manager REST API — Veda Technology Internship, Task 1.

Run locally:
    uvicorn app.main:app --reload

Interactive docs:
    Swagger UI -> http://127.0.0.1:8000/docs
    ReDoc      -> http://127.0.0.1:8000/redoc
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once on startup: creates tables if they don't already exist.
    await init_db()
    yield


app = FastAPI(
    title="Async Task Manager API",
    description="A simple async REST API built with FastAPI, SQLAlchemy (async) and Pydantic.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(tasks.router)


@app.get("/", tags=["Health"])
async def health_check():
    """Basic health check endpoint."""
    return {"status": "ok", "message": "Async Task Manager API is running"}
