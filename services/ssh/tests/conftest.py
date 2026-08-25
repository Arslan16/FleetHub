"""
Общие fixtures для тестов сервиса ssh.

Поднимает реальные SSH/SFTP-подключения к тестовому контейнеру (см.
`ssh/Makefile`), создаёт изолированную рабочую директорию на удалённом
сервере для каждого теста и настраивает HTTP/WebSocket клиентов
FastAPI-приложения с подменённым `SSHManager`, чтобы тесты не зависели
от глобального состояния сервиса.
"""
import contextlib
import os
import uuid

import asyncssh
import pytest
import pytest_asyncio

from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from dependencies import get_ssh_manager
from main import app
from ssh_manager import SSHManager, SSHSession


@pytest.fixture(scope="session")
def ssh_connection_config() -> dict[str, str | int]:
    """Параметры подключения к тестовому SSH-серверу, поднятому Makefile'ом."""
    return {
        "host": os.getenv("SSH_TEST_HOST", "localhost"),
        "port": int(os.getenv("SSH_TEST_PORT", "2222")),
        "username": os.getenv("SSH_TEST_USERNAME", "root"),
        "password": os.getenv("SSH_TEST_PASSWORD", "root"),
    }


@pytest_asyncio.fixture(scope="function")
async def manager():
    """Изолированный `SSHManager` на время одного теста."""
    ssh_manager = SSHManager()
    yield ssh_manager
    with contextlib.suppress(Exception):
        await ssh_manager.close_all()


@pytest_asyncio.fixture(scope="function")
async def session(manager: SSHManager, ssh_connection_config) -> SSHSession:
    """Реальная SSH-сессия, зарегистрированная в `manager`."""
    return await manager.connect(**ssh_connection_config)


@pytest_asyncio.fixture(scope="function")
async def raw_connection(ssh_connection_config):
    """
    Отдельное "сырое" SSH-подключение, используемое только для подготовки
    и проверки состояния тестового окружения (создание файлов, симлинков,
    проверка их наличия), в обход тестируемого кода сервиса.
    """
    async with asyncssh.connect(
        **ssh_connection_config,
        known_hosts=None,
    ) as connection:
        yield connection


@pytest_asyncio.fixture(scope="function")
async def remote_dir(raw_connection):
    """Изолированная временная директория на удалённом сервере."""
    path = f"/tmp/ssh-test-{uuid.uuid4().hex}"
    await raw_connection.run(f"mkdir -p {path}", check=True)

    yield path

    await raw_connection.run(f"rm -rf {path}", check=False)


@pytest_asyncio.fixture(scope="function")
async def client(manager: SSHManager):
    """Асинхронный HTTP клиент с подменённым `SSHManager`."""
    app.dependency_overrides[get_ssh_manager] = lambda: manager
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test/api") as ac:
        yield ac

    app.dependency_overrides.pop(get_ssh_manager, None)


@pytest.fixture
def ws_client(manager: SSHManager):
    """Синхронный `TestClient` для тестирования WebSocket-подключения."""
    app.dependency_overrides[get_ssh_manager] = lambda: manager

    with TestClient(app, base_url="http://test") as tc:
        yield tc

    app.dependency_overrides.pop(get_ssh_manager, None)
