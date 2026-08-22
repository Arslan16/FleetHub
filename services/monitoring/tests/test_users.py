import pytest
import pytest_asyncio

from database import UsersManager
from dependencies import get_users_manager
from models import Table
from schemas import UserContext
from utils import wait_for_engine_connect

from .factories import test_async_sessionmaker, test_engine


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
async def test_users_manager(session):
    manager = UsersManager(session)

    user_id = 1
    role = UserContext.UserRoles.client

    # Создание пользователя
    await manager.upsert_user(
        user_id=user_id,
        role=role.value
    )

    # Получение пользователя по роли
    user_ids = await manager.get_user_ids_by_status(role)

    assert user_ids == [user_id]

    # Обновление роли пользователя
    new_role = UserContext.UserRoles.admin

    await manager.upsert_user(
        user_id=user_id,
        role=new_role.value
    )

    # Пользователь теперь находится среди admin
    assert await manager.get_user_ids_by_status(new_role) == [user_id]

    # И больше не находится среди client
    assert await manager.get_user_ids_by_status(role) == []


@pytest.mark.asyncio
async def test_users_manager_exceptions(session, monkeypatch):
    manager = UsersManager(session)

    async def raise_exception(*args, **kwargs):
        raise Exception

    monkeypatch.setattr(
        session,
        "merge",
        raise_exception
    )

    await manager.upsert_user(
        user_id=1,
        role=UserContext.UserRoles.client.value
    )

    monkeypatch.setattr(
        session,
        "scalars",
        raise_exception
    )

    result = await manager.get_user_ids_by_status(
        UserContext.UserRoles.client
    )

    assert result == []
