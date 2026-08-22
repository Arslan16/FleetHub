import asyncio
import pytest
import pytest_asyncio

from collections.abc import Awaitable, Callable
from unittest.mock import MagicMock

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from database import MetricsManager
from dependencies import async_session_generator, authenticate_user
from main import app
from models import Table
from schemas import UserContext, RabbitMQQueueData, ResourceMetric, Heartbeat
from rmq_manager import RABBITMQ_MANAGER, RABBITMQ_METRICS_QUEUE
from utils import (
    cancel_async_task,
    wait_for_engine_connect,
    run_try_rabbitmq_connection_loop,
    register_callback_on_metrics_queue
)
from .factories import test_async_sessionmaker, test_engine


# фикстура для авторизации админа
async def fake_authenticate_user():
    return UserContext(id=1, role=UserContext.UserRoles.admin.value)


app.dependency_overrides[authenticate_user] = fake_authenticate_user


@pytest_asyncio.fixture(scope="function")
async def session():
    await wait_for_engine_connect(test_engine)
    async with test_engine.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with test_async_sessionmaker() as session:
        yield session
        await session.commit()

    await test_engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def ac(session: AsyncSession):
    app.dependency_overrides[async_session_generator] = lambda: session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test/api") as ac:
        yield ac

    app.dependency_overrides.pop(async_session_generator, None)


@pytest.mark.asyncio
async def test_accept_metrics(
    session: AsyncSession
):
    manager = MetricsManager(session=session)
    await run_try_rabbitmq_connection_loop()
    await register_callback_on_metrics_queue()
    metrics = Heartbeat(
        cpu=ResourceMetric(
            percent=10.0,
            value=20.0
        ),
        ram=ResourceMetric(
            percent=10.0,
            value=20.0
        ),
        disk=ResourceMetric(
            percent=10.0,
            value=20.0
        ),
    )
    message = RabbitMQQueueData(
        agent_id=1,
        metrics=metrics
    )

    await RABBITMQ_MANAGER.send_message_to_queue(
        queue_name=RABBITMQ_METRICS_QUEUE,
        message=message.model_dump_json(),
        agent_id=1
    )

    await manager.create(1, "ram", metrics.ram.model_dump())
    metrics = await manager.get_dict_metrics(1, 60)
    assert len(metrics) >= 1
    await session.commit()


@pytest.mark.asyncio
async def test_cancel_async_task():
    async def long_task():
        await asyncio.sleep(100)

    task = asyncio.create_task(long_task())

    await cancel_async_task(task)

    assert task.cancelled()

