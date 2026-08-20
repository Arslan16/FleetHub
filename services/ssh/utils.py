"""
Модуль вспомогательный функций для сервиса fleet
"""

import asyncio
import asyncpg
import asyncssh

from fastapi import WebSocket
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine


async def wait_for_engine_connect(
    engine: AsyncEngine,
    timeout: int = 30
) -> None:
    """
    Ожидание и проверка соединения с базой данных в бесконечном цикле

    Args:
        engine (AsyncEngine): Асинхронный движок sqlalchemy который нужно подключить
        timeout (int): В течение какого времени пытаться подключиться к бд

    Raises:
        TimeoutError: Если БД так и не стала ответила на подключение в течение `timeout`
    """
    deadline = asyncio.get_running_loop().time() + timeout
    while True:
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return
        except (
            OSError,
            asyncpg.CannotConnectNowError,
            asyncpg.ConnectionDoesNotExistError,
            ConnectionResetError,
            OperationalError
        ) as exc:
            if asyncio.get_running_loop().time() >= deadline:
                raise TimeoutError("Database did not become available") from exc

            await asyncio.sleep(1)


async def websocket_to_ssh(websocket: WebSocket, process: asyncssh.SSHClientProcess):
    while True:
        message = await websocket.receive_json()

        if message["type"] == "input":
            process.stdin.write(message["data"])

        elif message["type"] == "resize":
            process.change_terminal_size(
                message["cols"],
                message["rows"],
            )


async def ssh_to_websocket(websocket: WebSocket, process: asyncssh.SSHClientProcess):
    while True:
        data = await process.stdout.read(4096)

        if not data:
            break

        await websocket.send_json({
            "type": "output",
            "data": data,
        })


__all__: list[str] = [
    "wait_for_engine_connect",
    "websocket_to_ssh",
    "ssh_to_websocket"
]
