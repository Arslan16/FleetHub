import pytest
import pytest_asyncio

from database import MetricsManager

from models import Table
from utils import wait_for_engine_connect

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
async def test_metrics_manager_exceptions(session, monkeypatch):
    manager = MetricsManager(session)

    async def raise_execute_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "execute",
        raise_execute_exception,
    )

    # Ошибка получения метрик → None
    assert await manager.get_dict_metrics(
        agent_id=1,
        for_last_seconds=60,
    ) is None

    class BrokenSession:
        def add(self, *args, **kwargs):
            raise RuntimeError("Database error")

    manager = MetricsManager(BrokenSession())

    # Ошибка создания метрики не пробрасывается
    assert await manager.create(
        agent_id=1,
        code="cpu",
        data={
            "percent": 42.0,
            "value": 20.0,
        },
    ) is None
