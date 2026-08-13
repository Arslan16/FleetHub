import pytest
import pytest_asyncio

from database_utils import ServersManager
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
async def test_servers_manager(session):
    manager = ServersManager(session)

    user_id = 1
    server_id = 1
    ipv4 = "192.168.1.1"
    ipv6 = "2001:db8::1"

    server = await manager.create(
        user_id=user_id,
        domain="example.com",
        ipv4=ipv4,
        ipv6=ipv6,
        os="Ubuntu",
        agent_id="agent-1",
        status="online"
    )

    assert server is not None
    assert server.user_id == user_id
    assert server.domain == "example.com"
    assert server.ipv4 == ipv4
    assert server.ipv6 == ipv6
    assert server.os == "Ubuntu"
    assert server.agent_id == "agent-1"
    assert server.status == "online"

    server_id = server.id

    # Проверка существования по IPv4
    assert await manager.exists_by_ipv4(
        user_id=user_id,
        ipv4=ipv4
    ) is True

    # Проверка существования по IPv6
    assert await manager.exists_by_ipv6(
        user_id=user_id,
        ipv6=ipv6
    ) is True

    # Получение списка серверов пользователя
    servers = await manager.get_dict_list(user_id)

    assert len(servers) == 1
    assert servers[0]["id"] == server_id
    assert servers[0]["domain"] == "example.com"
    assert servers[0]["ipv4"] == ipv4
    assert servers[0]["ipv6"] == ipv6
    assert servers[0]["os"] == "Ubuntu"
    assert servers[0]["agent_id"] == "agent-1"
    assert servers[0]["status"] == "online"

    # Получение сервера по ID
    server = await manager.get_server_by_id(server_id)

    assert server is not None
    assert server["id"] == server_id
    assert server["domain"] == "example.com"
    assert server["ipv4"] == ipv4
    assert server["ipv6"] == ipv6

    # Проверка владельца
    assert await manager.is_user_server_owner(
        user_id=user_id,
        server_id=server_id
    ) is True

    # Обновление сервера
    assert await manager.update_server(
        user_id=user_id,
        server_id=server_id,
        domain="updated.example.com",
        ipv4="10.0.0.1",
        ipv6="2001:db8::2",
        agent_id="agent-2"
    ) is True

    # Проверка обновленных данных
    server = await manager.get_server_by_id(server_id)

    assert server is not None
    assert server["domain"] == "updated.example.com"
    assert server["ipv4"] == "10.0.0.1"
    assert server["ipv6"] == "2001:db8::2"
    assert server["agent_id"] == "agent-2"

    # Удаление сервера
    assert await manager.delete_server(
        user_id=user_id,
        server_id=server_id
    ) is True

    # После удаления сервер больше не существует
    assert await manager.is_user_server_owner(
        user_id=user_id,
        server_id=server_id
    ) is False

    assert await manager.get_server_by_id(server_id) is None
    assert await manager.get_dict_list(user_id) == []


@pytest.mark.asyncio
async def test_servers_manager_exceptions(session, monkeypatch):
    manager = ServersManager(session)

    async def raise_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "scalar",
        raise_exception
    )

    # Ошибка exists_by_ipv4 → True
    assert await manager.exists_by_ipv4(
        user_id=1,
        ipv4="192.168.1.1"
    ) is True

    # Ошибка exists_by_ipv6 → True
    assert await manager.exists_by_ipv6(
        user_id=1,
        ipv6="2001:db8::1"
    ) is True

    # Ошибка is_user_server_owner → False
    assert await manager.is_user_server_owner(
        user_id=1,
        server_id=1
    ) is False

    async def raise_execute_exception(*args, **kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        session,
        "execute",
        raise_execute_exception
    )

    # Ошибка get_dict_list → []
    assert await manager.get_dict_list(
        user_id=1
    ) == []

    # Ошибка get_server_by_id → None
    assert await manager.get_server_by_id(
        server_id=1
    ) is None

    # Ошибка update_server → False
    assert await manager.update_server(
        user_id=1,
        server_id=1
    ) is False

    # Ошибка delete_server → False
    assert await manager.delete_server(
        user_id=1,
        server_id=1
    ) is False
