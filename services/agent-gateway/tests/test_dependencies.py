import pytest
import pytest_asyncio
import httpx

from fastapi import HTTPException
from starlette import status

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database_utils import UsersManager, AgentManager
from dependencies import authenticate_user, authenticate_agent, check_server_ownership
from models import Table
from schemas import UserContext, ServerId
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
async def test_authenticate_successful(monkeypatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_200_OK, json={"ok": True, "id": 1, "role": "client"})

    class MockRequest:
        cookies = None

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    #with pytest.raises(HTTPException) as exc_info:
    user_context = await authenticate_user(MockRequest)
    assert isinstance(user_context, UserContext)
    assert user_context.id == 1
    assert user_context.role == "client"


@pytest.mark.asyncio
async def test_authenticate_unsuccessful(monkeypatch):
    class MockClient:
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc, tb):
            return None
        async def post(self, *args, **kwargs):
            return httpx.Response(status.HTTP_401_UNAUTHORIZED)

    class MockRequest:
        cookies = None

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)
    #with pytest.raises(HTTPException) as exc_info:
    with pytest.raises(HTTPException) as exc_info:
        await authenticate_user(MockRequest)

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Authentication failed"


@pytest.mark.asyncio
async def test_get_user_ids_by_status():
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        first_user_id: int = 1
        second_user_id: int = 2
        manager = UsersManager(session)
        await manager.upsert_user(first_user_id, "client")
        await manager.upsert_user(second_user_id, "client")
        await session.commit()
        user_ids = await manager.get_user_ids_by_status(UserContext.UserRoles.client)
        assert first_user_id in user_ids
        assert second_user_id in user_ids


@pytest.mark.asyncio
async def test_authenticate_agent_successful(session):
    manager = AgentManager(session)

    token = "a" * 32

    await manager.create_agent(
        token=token,
        server_id=1,
        user_id=1
    )
    await session.commit()

    agent = await manager.get_agent_by_token(token)
    await session.commit()

    result = await authenticate_agent(
        raw_header=f"Bearer {token}",
        manager=manager
    )

    assert result is agent
    assert result.token.hex == token
    assert result.server_id == 1
    assert result.user_id == 1


@pytest.mark.asyncio
async def test_authenticate_agent_missing_header():
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = AgentManager(session)

        with pytest.raises(HTTPException) as exc_info:
            await authenticate_agent(
                raw_header=None,
                manager=manager
            )

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Authorization header is missing"


@pytest.mark.asyncio
async def test_authenticate_agent_invalid_scheme():
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = AgentManager(session)

        with pytest.raises(HTTPException) as exc_info:
            await authenticate_agent(
                raw_header="Basic " + "a" * 32,
                manager=manager
            )

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Invalid authorization scheme"


@pytest.mark.asyncio
async def test_authenticate_agent_bad_token():
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = AgentManager(session)

        with pytest.raises(HTTPException) as exc_info:
            await authenticate_agent(
                raw_header="Bearer short",
                manager=manager
            )

    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert exc_info.value.detail == "Bad token"


@pytest.mark.asyncio
async def test_authenticate_agent_endpoint_not_found(
    monkeypatch: pytest.MonkeyPatch,
):
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = AgentManager(session)

        token = "a" * 32

        async def fake_is_token_exists(token: str) -> bool:
            return False

        async def fake_get_agent_by_token(token: str):
            return None

        monkeypatch.setattr(
            manager,
            "is_token_exists",
            fake_is_token_exists
        )
        monkeypatch.setattr(
            manager,
            "get_agent_by_token",
            fake_get_agent_by_token
        )

        with pytest.raises(HTTPException) as exc_info:
            await authenticate_agent(
                raw_header=f"Bearer {token}",
                manager=manager
            )

    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert exc_info.value.detail == "Agent Not Found. (Endpoint exists)"


@pytest.mark.asyncio
async def test_authenticate_agent_bad_manager(
    monkeypatch: pytest.MonkeyPatch,
):
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        manager = AgentManager(session)

        async def fake_is_token_exists(token: str) -> bool:
            raise RuntimeError("Database error")

        monkeypatch.setattr(
            manager,
            "is_token_exists",
            fake_is_token_exists
        )

        with pytest.raises(HTTPException) as exc_info:
            await authenticate_agent(
                raw_header="Bearer " + "a" * 32,
                manager=manager
            )

    assert exc_info.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert exc_info.value.detail == "Internal Server Error"


@pytest.mark.asyncio
async def test_check_server_ownership_successful(monkeypatch):
    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, *args, **kwargs):
            return httpx.Response(
                status.HTTP_200_OK,
                json={"ok": True}
            )

    class MockRequest:
        cookies = None

    user = UserContext(
        id=1,
        role=UserContext.UserRoles.client
    )

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    result = await check_server_ownership(
        MockRequest(),
        ServerId(id=1),
        user=user,
    )

    assert result is user


@pytest.mark.asyncio
async def test_check_server_ownership_not_found(monkeypatch):
    class MockClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, *args, **kwargs):
            return httpx.Response(
                status.HTTP_403_FORBIDDEN,
                json={"ok": False}
            )

    class MockRequest:
        cookies = None

    user = UserContext(
        id=1,
        role=UserContext.UserRoles.client
    )

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)

    with pytest.raises(HTTPException) as exc_info:
        await check_server_ownership(
            MockRequest(),
            ServerId(id=1),
            user=user,
        )

    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
