import pytest
import pytest_asyncio

from fastapi import status
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database import MetricsManager
from dependencies import (
    async_session_generator,
    authenticate_user
)
from main import app
from models import Table
from schemas import UserContext
from utils import wait_for_engine_connect


# фикстура для авторизации админа
async def fake_authenticate_user():
    return UserContext(id=1, role=UserContext.UserRoles.admin.value)


async def fake_check_server_ownership():
    return True


app.dependency_overrides[authenticate_user] = fake_authenticate_user


@pytest_asyncio.fixture(scope="function")
async def session():
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session
        await session.commit()

    await ASYNC_ENGINE.dispose()


@pytest_asyncio.fixture(scope="function")
async def ac(session: AsyncSession):
    app.dependency_overrides[async_session_generator] = lambda: session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test/api") as ac:
        yield ac

    app.dependency_overrides.pop(async_session_generator, None)


@pytest.mark.asyncio
async def test_get_metrics(
    ac: AsyncClient,
    session: AsyncSession,
):
    manager = MetricsManager(session)

    await manager.create(
        agent_id=1,
        code="cpu",
        data={
            "percent": 42.5,
            "value": 20.0,
        },
    )

    await manager.create(
        agent_id=1,
        code="ram",
        data={
            "percent": 63.2,
            "value": 30.0,
        },
    )

    await manager.create(
        agent_id=2,
        code="cpu",
        data={
            "percent": 99.9,
            "value": 50.0,
        },
    )

    await session.commit()

    response = await ac.post(
        "/get-metrics",
        json={
            "id": 1,
            "for_last_seconds": 60,
        },
    )

    assert response.status_code == status.HTTP_200_OK

    result = response.json()

    total_metrics_count: int = 2
    assert len(result) == total_metrics_count
    assert {metric["code"] for metric in result} == {"cpu", "ram"}
