import pytest_asyncio
import config

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from config import ASYNC_ENGINE, FASTAPI_ASYNC_SESSIONMAKER
from dependencies import async_session_generator, authenticate_user, check_server_ownership
from main import app
from models import Table
from schemas import UserContext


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
