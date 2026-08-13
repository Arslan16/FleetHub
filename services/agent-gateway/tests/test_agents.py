import pytest
import pytest_asyncio

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database_utils import AgentManager
from models import Table
from utils import wait_for_engine_connect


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


@pytest.mark.asyncio
async def test_agent_manager(session):
    manager = AgentManager(session)

    token = "a" * 32
    server_id = 1
    user_id = 1

    # Токена ещё нет
    assert await manager.is_token_exists(token) is False

    # Создание агента
    agent_id = await manager.create_agent(
        token=token,
        server_id=server_id,
        user_id=user_id
    )
    assert agent_id is not None

    # Токен существует
    assert await manager.is_token_exists(token) is True

    # Агент существует
    assert await manager.is_agent_exists(
        server_id=server_id,
        token=token
    ) is True

    # Получение по token
    agent = await manager.get_agent_by_token(token)

    assert agent is not None
    assert agent.id == agent_id
    assert agent.token.hex == token
    assert agent.server_id == server_id
    assert agent.user_id == user_id

    # Получение по server_id
    agent = await manager.get_agent_by_server_id(server_id)

    assert agent is not None
    assert agent.id == agent_id

    # Проверка владельца
    assert await manager.is_user_agent_owner(
        server_id=server_id,
        user_id=user_id
    ) is True

    # Отзыв агента
    assert await manager.revoke_agent_by_server_id(
        server_id=server_id,
        user_id=user_id
    ) is True

    # После удаления агент больше не существует
    assert await manager.is_agent_exists(
        server_id=server_id,
        token=token
    ) is False

    assert await manager.get_agent_by_token(token) is None
    assert await manager.get_agent_by_server_id(server_id) is None


@pytest.mark.asyncio
async def test_agent_manager_exceptions(session, monkeypatch):
    manager = AgentManager(session)

    async def raise_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "scalar",
        raise_exception
    )

    # Ошибка is_token_exists → True
    assert await manager.is_token_exists(
        token="a" * 32
    ) is True

    # Ошибка is_agent_exists → True
    assert await manager.is_agent_exists(
        server_id=1,
        token="a" * 32
    ) is True

    # Ошибка get_agent_by_token → None
    assert await manager.get_agent_by_token(
        token="a" * 32
    ) is None

    # Ошибка get_agent_by_server_id → None
    assert await manager.get_agent_by_server_id(
        server_id=1
    ) is None

    # Ошибка is_user_agent_owner → False
    assert await manager.is_user_agent_owner(
        server_id=1,
        user_id=1
    ) is False

    async def raise_execute_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "execute",
        raise_execute_exception
    )

    # Ошибка revoke_agent_by_server_id → False
    assert await manager.revoke_agent_by_server_id(
        server_id=1,
        user_id=1
    ) is False

    async def raise_commit_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "commit",
        raise_commit_exception
    )

    # Ошибка create_agent → None
    assert await manager.create_agent(
        token="a" * 32,
        server_id=1,
        user_id=1
    ) is None
