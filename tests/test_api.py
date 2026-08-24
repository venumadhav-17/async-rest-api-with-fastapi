"""
Integration tests for the Task Manager API.

Runs against an in-memory SQLite database (isolated per test session) so
the tests never touch the real tasks.db file, and can run in CI without
any external services.

Run with:
    pytest -v
"""

import asyncio

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, future=True)
TestSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_database():
    """Create fresh tables before each test and drop them after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient):
    payload = {"title": "Write tests", "description": "Cover the CRUD routes", "status": "pending"}
    response = await client.post("/tasks", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_task_missing_title_fails_validation(client: AsyncClient):
    response = await client.post("/tasks", json={"description": "no title here"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks(client: AsyncClient):
    await client.post("/tasks", json={"title": "Task A"})
    await client.post("/tasks", json={"title": "Task B"})

    response = await client.get("/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_single_task(client: AsyncClient):
    created = await client.post("/tasks", json={"title": "Fetch me"})
    task_id = created.json()["id"]

    response = await client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Fetch me"


@pytest.mark.asyncio
async def test_get_nonexistent_task_returns_404(client: AsyncClient):
    response = await client.get("/tasks/9999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_task(client: AsyncClient):
    created = await client.post("/tasks", json={"title": "Old title"})
    task_id = created.json()["id"]

    response = await client.patch(f"/tasks/{task_id}", json={"status": "completed"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["title"] == "Old title"  # untouched field stays the same


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient):
    created = await client.post("/tasks", json={"title": "Delete me"})
    task_id = created.json()["id"]

    delete_response = await client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204

    get_response = await client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404
