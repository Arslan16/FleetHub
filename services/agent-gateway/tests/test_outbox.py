import asyncio
import pytest
import pytest_asyncio

from config import FASTAPI_ASYNC_SESSIONMAKER, ASYNC_ENGINE
from models import Table
from utils import (
    cancel_async_task,
    run_try_rabbitmq_connection_loop,
)

@pytest_asyncio.fixture(scope="function")
async def session():
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session
        await session.commit()

    await ASYNC_ENGINE.dispose()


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


# @pytest.mark.asyncio
# async def test_run_outbox_polling(
#     monkeypatch: pytest.MonkeyPatch,
#     session
# ):
#     manager = OutboxManager(session)
#     for i in range(10):
#         await manager.create(i, {"message": i}, RABBITMQ_METRICS_QUEUE)
#     await session.commit()

#     iteration_finished = asyncio.Event()

#     async def fake_sleep(delay):
#         iteration_finished.set()
#         await asyncio.Event().wait()

#     monkeypatch.setattr(
#         "utils.asyncio.sleep",
#         fake_sleep,
#     )

#     await run_outbox_polling(
#         rmq_manager=RABBITMQ_MANAGER,
#         time_delay=2
#     )
