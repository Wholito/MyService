import pytest
from typing import AsyncGenerator

from httpx import AsyncClient

from app.main import app
from app.core.database import Base, engine


@pytest.fixture(scope="session", autouse=True)
async def prepare_database() -> AsyncGenerator[None, None]:
    """
    Create all tables before tests and drop them afterwards.

    Tests expect a disposable database pointed to by DATABASE_URL.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_create_and_get_order(client: AsyncClient):
    # Create order
    response = await client.post(
        "/orders/",
        json={"title": "Test order", "quantity": 2},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] > 0
    assert data["title"] == "Test order"
    assert data["quantity"] == 2
    assert data["status"] == "NEW"

    order_id = data["id"]

    # Fetch order by id
    response_get = await client.get(f"/orders/{order_id}")
    assert response_get.status_code == 200
    data_get = response_get.json()
    assert data_get["id"] == order_id
    assert data_get["title"] == "Test order"

