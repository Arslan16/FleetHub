import pytest
import pytest_asyncio
import config

from hypothesis import given, settings
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database_utils import AgentManager
from dependencies import async_session_generator, authenticate_user, check_server_ownership
from main import app
from models import Table
from schemas import UserContext


from .factories import (
    my_hypothesis_settings,
    server_id_factory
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
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            decode_responses=True,
        ),
    )

@pytest.mark.asyncio
@given(server_id=server_id_factory)
@settings(**my_hypothesis_settings)
async def test_success_gen_token_and_register(ac: AsyncClient, server_id: int):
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
    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_200_OK

    # Проверка на то что токен пропал из редис после регистрации
    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED



@pytest.mark.asyncio
@given(server_id=server_id_factory)
@settings(**my_hypothesis_settings)
async def test_repeat_registration(ac: AsyncClient, server_id: int):
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    token: str = resp.json()["token"]
    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_200_OK

    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    token: str = resp.json()["token"]
    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio
@given(server_id=server_id_factory)
@settings(**my_hypothesis_settings)
async def test_bad_db_write_record(ac: AsyncClient, monkeypatch: pytest.MonkeyPatch, server_id: int):
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert resp.status_code == status.HTTP_200_OK
    assert "token" in resp.json()
    token: str = resp.json()["token"]

    async def bad_create_agent(*args, **kwargs):
        return None

    monkeypatch.setattr(
        AgentManager,
        "create_agent",
        bad_create_agent
    )

    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


@pytest.mark.asyncio
@given(server_id=server_id_factory)
@settings(**my_hypothesis_settings)
async def test_get_token(ac: AsyncClient, server_id: int):
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)
    resp = await ac.post("/gen-token", json={"id": server_id})
    assert "token" in resp.json()
    token: str = resp.json()["token"]
    resp = await ac.post("/register", json={"token": token})
    assert resp.status_code == status.HTTP_200_OK

    resp = await ac.post("/get-agent-info", json={"id": server_id})
    assert "token" in resp.json()
    assert "id" in resp.json()
    existed_token: str = resp.json()["token"]
    assert token == existed_token

    resp = await ac.post("/get-agent-info", json={"id": server_id})
    assert "token" in resp.json()
    assert "id" in resp.json()
    existed_token: str = resp.json()["token"]
    assert token == existed_token

    resp = await ac.post("/get-agent-info", json={"id": server_id+1})
    assert resp.status_code == status.HTTP_404_NOT_FOUND
