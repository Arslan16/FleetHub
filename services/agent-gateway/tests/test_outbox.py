import asyncio
import pytest
import pytest_asyncio
import contextlib
import uuid

from database_utils import OutboxManager
from rmq_manager import RABBITMQ_METRICS_QUEUE, RABBITMQ_MANAGER
from models import Table
from utils import (
    cancel_async_task,
    run_try_rabbitmq_connection_loop,
    run_outbox_polling,
    wait_for_engine_connect
)
from .factories import test_engine, test_async_sessionmaker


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


@pytest.mark.asyncio
async def test_cancel_async_task():
    async def long_task():
        await asyncio.sleep(100)

    task = asyncio.create_task(long_task())

    await cancel_async_task(task)

    assert task.cancelled()


@pytest.mark.asyncio
async def test_cancel_async_task_with_none():
    await cancel_async_task(None)


@pytest.mark.asyncio
async def test_run_try_rabbitmq_connection_loop(monkeypatch):
    class MockRabbitMQManager:
        def __init__(self):
            self.available = False
            self.connect_calls = 0

        def is_available(self):
            return self.available

        async def connect(self):
            self.connect_calls += 1
            self.available = True

    manager = MockRabbitMQManager()

    monkeypatch.setattr(
        "utils.RABBITMQ_MANAGER",
        manager
    )

    await run_try_rabbitmq_connection_loop()

    assert manager.connect_calls == 1
    assert manager.is_available() is True


@pytest.mark.asyncio
async def test_run_outbox_polling(
    monkeypatch: pytest.MonkeyPatch,
    session
):
    manager = OutboxManager(session)
    quantity_msgs_to_create: int = 10
    for i in range(quantity_msgs_to_create):
        await manager.create(i, {"message": i}, RABBITMQ_METRICS_QUEUE)
    await session.commit()

    msgs = await manager.get_messages()
    assert len(msgs) == quantity_msgs_to_create

    await run_try_rabbitmq_connection_loop()

    async def fake_sleep(delay):
        raise InterruptedError()

    monkeypatch.setattr(
        "utils.asyncio.sleep",
        fake_sleep,
    )

    class FakeSessionMaker:
        def __init__(self, session):
            self.session = session

        async def __aenter__(self):
            return self.session

        async def __aexit__(self, exc_type, exc_value, traceback):
            return False

    monkeypatch.setattr(
        "utils.OUTBOX_ASYNC_SESSIONMAKER",
        lambda: FakeSessionMaker(session)
    )

    with contextlib.suppress(InterruptedError):
        await run_outbox_polling(
            rmq_manager=RABBITMQ_MANAGER,
            time_delay=1
        )

    await RABBITMQ_MANAGER.close()


@pytest.mark.asyncio
async def test_outbox_manager_exceptions(session, monkeypatch):
    manager = OutboxManager(session)

    def raise_add_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "add",
        raise_add_exception
    )

    # Ошибка create → исключение перехватывается
    assert await manager.create(
        agent_id=1,
        payload={"test": True},
        queue="test_queue"
    ) is None

    async def raise_scalars_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "scalars",
        raise_scalars_exception
    )

    # Ошибка get_messages → []
    assert await manager.get_messages() == []

    # Ошибка get_messages с limit → []
    assert await manager.get_messages(limit=10) == []

    async def raise_execute_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "execute",
        raise_execute_exception
    )

    # Ошибка delete_message → None
    assert await manager.delete_message(
        uuid.uuid4()
    ) is None
