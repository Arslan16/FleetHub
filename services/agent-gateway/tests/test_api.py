import pytest
import pytest_asyncio
import config
import uuid

from hypothesis import given, settings
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database import AgentManager
from dependencies import (
    async_session_generator,
    authenticate_agent,
    authenticate_user,
    check_server_ownership
)
from main import app
from models import Table, OutboxTable, AgentTable
from schemas import UserContext, RegisterAgent
from rmq_manager import RABBITMQ_MANAGER
from utils import wait_for_engine_connect, run_try_rabbitmq_connection_loop


from .factories import (
    my_hypothesis_settings,
    server_id_factory,
    register_agent_factory
)

# фикстура для авторизации админа
async def fake_authenticate_user():
    return UserContext(id=1, role=UserContext.UserRoles.admin.value)


async def fake_check_server_ownership():
    return True


app.dependency_overrides[authenticate_user] = fake_authenticate_user
app.dependency_overrides[check_server_ownership] = fake_check_server_ownership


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


@pytest_asyncio.fixture(autouse=True)
async def redis_cleanup(monkeypatch):
    yield

    await config.REDIS.aclose()

    monkeypatch.setattr(
        config,
        "REDIS",
        config.Redis(
            host=config.settings.redis_host,
            port=config.settings.redis_port,
            decode_responses=True,
        ),
    )

@pytest.mark.asyncio
@given(server_id=server_id_factory, register_agent=register_agent_factory)
@settings(**my_hypothesis_settings)
async def test_success_gen_token_and_register(ac: AsyncClient, server_id: int, register_agent: RegisterAgent):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)
    # Стандартная "Правильная" регистрация
    default_uuid_hex_lenght: int = 32
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert resp.status_code == status.HTTP_200_OK

    # Проверка на то что редис выдает одинаковые токены в короткий промежуток времени
    repeat_resp = await ac.post("/gen-token", json={"id": server_id})
    assert resp.status_code == status.HTTP_200_OK
    assert repeat_resp.status_code == status.HTTP_200_OK
    assert "token" in resp.json()
    assert "token" in repeat_resp.json()
    assert resp.json()["token"] == repeat_resp.json()["token"]
    token: str = resp.json()["token"]
    assert len(token) == default_uuid_hex_lenght
    register_agent.token = token
    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_200_OK

    # Проверка на то что токен пропал из редис после регистрации
    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
@given(server_id=server_id_factory, register_agent=register_agent_factory)
@settings(**my_hypothesis_settings)
async def test_repeat_registration(ac: AsyncClient, server_id: int, register_agent: RegisterAgent):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    register_agent.token = resp.json()["token"]
    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_200_OK

    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    register_agent.token = resp.json()["token"]
    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio
@given(server_id=server_id_factory, register_agent=register_agent_factory)
@settings(**my_hypothesis_settings)
async def test_bad_db_write_record(
    ac: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
    server_id: int,
    register_agent: RegisterAgent
):
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert resp.status_code == status.HTTP_200_OK
    assert "token" in resp.json()
    register_agent.token = resp.json()["token"]

    async def bad_create_agent(*args, **kwargs):
        return None

    monkeypatch.setattr(
        AgentManager,
        "create_agent",
        bad_create_agent
    )

    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


@pytest.mark.asyncio
@given(server_id=server_id_factory, register_agent=register_agent_factory)
@settings(**my_hypothesis_settings)
async def test_get_token(ac: AsyncClient, server_id: int, register_agent: RegisterAgent):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    register_agent.token = resp.json()["token"]
    resp = await ac.post("/register", json=register_agent.model_dump())
    assert resp.status_code == status.HTTP_200_OK

    resp = await ac.post("/get-agent-info", json={"id": server_id})
    assert "token" in resp.json()
    assert "id" in resp.json()
    existed_token: str = resp.json()["token"]
    assert register_agent.token == existed_token

    resp = await ac.post("/get-agent-info", json={"id": server_id})
    assert "token" in resp.json()
    assert "id" in resp.json()
    existed_token: str = resp.json()["token"]
    assert register_agent.token == existed_token

    resp = await ac.post("/get-agent-info", json={"id": server_id+1})
    assert resp.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_heartbeat(
    ac: AsyncClient,
    session: AsyncSession
):
    agent = AgentTable(
        token=uuid.uuid4(),
        user_id=1,
        server_id=1,
    )
    session.add(agent)
    await session.commit()
    await session.refresh(agent)

    async def fake_authenticate_agent():
        return agent

    app.dependency_overrides[authenticate_agent] = fake_authenticate_agent

    await run_try_rabbitmq_connection_loop()

    metrics = {
        "cpu": 42.5,
        "ram": 63.2,
        "disk": 71.8,
    }

    try:
        response = await ac.post(
            "/heartbeat",
            json=metrics,
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"ok": True}

        result = await session.scalar(
            select(OutboxTable).where(
                OutboxTable.agent_id == agent.id
            )
        )

        assert result is None

    finally:
        await RABBITMQ_MANAGER.close()


@pytest.mark.asyncio
@given(server_id=server_id_factory)
@settings(**my_hypothesis_settings)
async def test_revoke_token_success(
    ac: AsyncClient,
    session: AsyncSession,
    server_id: int
):
    token = "a" * 32
    user_id = 1

    manager = AgentManager(session)

    await manager.create_agent(
        token=token,
        server_id=server_id,
        user_id=user_id
    )

    resp = await ac.post(
        "/revoke-token",
        json={"id": server_id}
    )

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["ok"] is True

    agent = await manager.get_agent_by_server_id(server_id)
    assert agent is None


@pytest.mark.asyncio
async def test_revoke_token_failure(
    monkeypatch,
    ac: AsyncClient,
    session: AsyncSession
):
    token = "a" * 32
    user_id = 1

    manager = AgentManager(session)

    await manager.create_agent(
        token=token,
        server_id=1,
        user_id=user_id
    )
    async def fake_revoke_agent_by_server_id(*args, **kwargs):
        return False

    monkeypatch.setattr(AgentManager, "revoke_agent_by_server_id", fake_revoke_agent_by_server_id)

    resp = await ac.post(
        "/revoke-token",
        json={"id": 1}
    )

    assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR

    monkeypatch.setattr(AgentManager, "is_user_agent_owner", fake_revoke_agent_by_server_id)

    resp = await ac.post(
        "/revoke-token",
        json={"id": 1}
    )

    assert resp.status_code == status.HTTP_403_FORBIDDEN
