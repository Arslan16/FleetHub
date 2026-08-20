import pytest
import pytest_asyncio

from hypothesis import given, settings
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from main import app
from dependencies import async_session_generator, authenticate_user, authenticate_service
from models import Table
from schemas import (
    create_server_model_json,
    overview_server_model_json,
    UserContext,
    Server,
    UpdateServer,
    ServerInfoFromAgent
)
from utils import wait_for_engine_connect

from .factories import (
    my_hypothesis_settings,
    server_factory,
    server_info_from_agent_factory
)

# фикстура для авторизации админа
async def fake_admin_user():
    return UserContext(id=1, role=UserContext.UserRoles.admin.value)


async def fake_authenticate_service():
    return True


app.dependency_overrides[authenticate_user] = fake_admin_user
app.dependency_overrides[authenticate_service] = fake_authenticate_service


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
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.pop(async_session_generator, None)


@pytest.mark.asyncio
async def test_create_server_get_handler(ac: AsyncClient):
    response = await ac.get("/api/create")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == create_server_model_json

    response = await ac.get("/api/get-full-info")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == overview_server_model_json


@pytest.mark.asyncio
@given(server=server_factory)
@settings(**my_hypothesis_settings)
async def test_create_server_post_handler(ac: AsyncClient, server: Server):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)
    response = await ac.post(
        "/api/create",
        json=server.model_dump()
    )
    assert response.status_code == status.HTTP_200_OK
    assert "id" in response.json()
    server_id: int = response.json()['id']
    response = await ac.post(
        "/api/get-full-info",
        json={
            "id": server_id
        }
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['server']['editable']['domain'] == server.domain

    response = await ac.get(
        "/api/list"
    )
    assert response.status_code == status.HTTP_200_OK

    response = await ac.post(
        "/api/delete",
        json={
            "id": server_id
        }
    )
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
@given(server=server_factory)
@settings(**my_hypothesis_settings)
async def test_update_server_post_handler(ac: AsyncClient, server: Server):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    response = await ac.post(
        "/api/create",
        json=server.model_dump()
    )
    assert response.status_code == status.HTTP_200_OK
    assert "id" in response.json()
    server_id: int = response.json()['id']

    another_server = UpdateServer(
        id=server_id,
        domain=f"updated.{server.domain}",
        ipv4="192.0.2.1",
        ipv6="2001:db8::1"
    )
    response = await ac.post(
        "/api/update",
        json=another_server.model_dump()
    )
    assert response.status_code == status.HTTP_200_OK

    response = await ac.post(
        "/api/get-full-info",
        json={
            "id": server_id
        }
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['server']['editable']['ipv4'] == another_server.ipv4
    assert response.json()['server']['editable']['domain'] == another_server.domain


@pytest.mark.asyncio
@given(server=server_factory)
@settings(**my_hypothesis_settings)
async def test_check_ownership(ac: AsyncClient, server: Server):
    await wait_for_engine_connect(ASYNC_ENGINE)
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    response = await ac.post(
        "/api/create",
        json=server.model_dump()
    )
    assert response.status_code == status.HTTP_200_OK
    assert "id" in response.json()
    server_id: int = response.json()['id']

    response = await ac.post(
        "/api/check-ownership",
        json={"id": server_id}
    )

    assert response.status_code == status.HTTP_200_OK

    response = await ac.post(
        "/api/check-ownership",
        json={"id": server_id+1}
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio
@given(server=server_factory, server_system_info=server_info_from_agent_factory)
@settings(**my_hypothesis_settings)
async def test_update_server_os_post_handler(
    ac: AsyncClient,
    server: Server,
    server_system_info: ServerInfoFromAgent
):
    await wait_for_engine_connect(ASYNC_ENGINE)

    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    response = await ac.post(
        "/api/create",
        json=server.model_dump()
    )

    assert response.status_code == status.HTTP_200_OK
    server_id: int = response.json()["id"]
    server_system_info.id = server_id

    response = await ac.post(
        "/internal/update-system-info",
        json=server_system_info.model_dump()
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "ok": True
    }

    response = await ac.post(
        "/api/get-full-info",
        json={
            "id": server_id
        }
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["server"]["static"]["os"] == server_system_info.os


@pytest.mark.asyncio
@given(server=server_factory, server_system_info=server_info_from_agent_factory)
@settings(**my_hypothesis_settings)
async def test_update_server_os_post_handler_exception(
    ac: AsyncClient,
    session: AsyncSession,
    server: Server,
    server_system_info: ServerInfoFromAgent,
    monkeypatch
):
    await wait_for_engine_connect(ASYNC_ENGINE)

    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.drop_all)
        await conn.run_sync(Table.metadata.create_all)

    response = await ac.post(
        "/api/create",
        json=server.model_dump()
    )

    assert response.status_code == status.HTTP_200_OK
    server_id: int = response.json()["id"]
    server_system_info.id = server_id

    async def fake_execute(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr(session, "execute", fake_execute)

    response = await ac.post(
        "/internal/update-system-info",
        json=server_system_info.model_dump()
    )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json() == {
        "ok": False,
        "error": "internal Server Error"
    }
