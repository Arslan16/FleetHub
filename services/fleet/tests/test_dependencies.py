import pytest
import pytest_asyncio
import httpx

from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from database_utils import UsersManager
from dependencies import async_session_generator, authenticate_user
from main import app
from models import Table
from schemas import UserContext


from .factories import (
    engine,
    test_async_session_maker
)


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

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Authentication failed"


@pytest.mark.asyncio
async def test_get_user_ids_by_status():
    async with engine.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    async with test_async_session_maker() as session:
        manager = UsersManager(session)
        await manager.upsert_user(1, "client")
        await manager.upsert_user(2, "client")
        await session.commit()
        user_ids = await manager.get_user_ids_by_status(UserContext.UserRoles.client)
        assert 1 in user_ids
        assert 2 in user_ids
