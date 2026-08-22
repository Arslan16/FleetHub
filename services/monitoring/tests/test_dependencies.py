import pytest
import pytest_asyncio
import httpx

from fastapi import HTTPException
from starlette import status
from unittest.mock import AsyncMock

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from database import UsersManager
from dependencies import authenticate_user, get_users_manager
from models import Table
from schemas import UserContext

from .factories import test_engine, test_async_sessionmaker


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
async def test_get_users_manager_success():
    session = AsyncMock()

    generator = get_users_manager(session)

    manager = await anext(generator)

    assert isinstance(manager, UsersManager)

    with pytest.raises(StopAsyncIteration):
        await anext(generator)

    session.commit.assert_awaited_once()
    session.rollback.assert_not_awaited()
    session.close.assert_awaited_once()
