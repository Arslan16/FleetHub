"""
Точка входа FastAPI сервиса.

Содержит создание и настройку приложения, управление жизненным циклом,
подключение middleware и API маршрутов.

При запуске выполняется:
    - проверка подключения к PostgreSQL;
    - создание таблиц базы данных;
    - настройка middleware;
    - подключение API маршрутов.

При завершении выполняется:
    - закрытие активных сессий базы данных;
    - освобождение подключения SQLAlchemy.
"""
import asyncio
import uvicorn

from aiormq import AMQPConnectionError
from asyncpg import CannotConnectNowError
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import close_all_sessions

from contextlib import asynccontextmanager

from api import api_rt
from config import (
    ASYNC_ENGINE,
    PROJECT_NAME,
    HOST,
    PORT,
    limiter
)
from models import Table
from logger import logger
from rmq_manager import RABBITMQ_MANAGER
from utils import run_outbox_polling


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управляет жизненным циклом FastAPI приложения.

    При запуске ожидает доступность PostgreSQL и создает структуру таблиц.
    При завершении освобождает ресурсы базы данных.

    Args:
        app (FastAPI):
            Экземпляр запущенного приложения.
    """
    polling_task: asyncio.Task | None = None
    while True:
        try:
            async with ASYNC_ENGINE.begin() as conn:
                await conn.execute(text("SELECT 1"))
                await conn.run_sync(Table.metadata.create_all)

            logger.info("Подключение к базе данных успешно!")
            break

        except (OperationalError, OSError, CannotConnectNowError) as exc:
            logger.error(f"Не удалось подключиться к базе данных: {exc}")
            await asyncio.sleep(2)

    while not RABBITMQ_MANAGER.is_available():
        try:
            await RABBITMQ_MANAGER.connect()
        except AMQPConnectionError as exc:
            logger.exception(exc)
            await asyncio.sleep(2)

    logger.info(f"{PROJECT_NAME} запущено!")
    polling_task: asyncio.Task = asyncio.create_task(run_outbox_polling(RABBITMQ_MANAGER, 5))

    yield

    if polling_task:
        polling_task.cancel()

        try:
            await polling_task
        except asyncio.CancelledError as exc:
            logger.exception(exc)

    await close_all_sessions()
    await ASYNC_ENGINE.dispose()


app: FastAPI = FastAPI(
    lifespan=lifespan,
    root_path=f"/{PROJECT_NAME}"
)
"Главное приложений FastAPI"

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def exception_handler(request: Request, exc: Exception):
    """
    Глобальный обработчик необработанных исключений FastAPI.

    Перехватывает ошибки, которые не были обработаны внутри приложения,
    записывает информацию об исключении и HTTP-запросе в систему логирования,
    после чего возвращает стандартный ответ с кодом 500.

    Args:
        request (Request):
            Текущий HTTP запрос, вызвавший исключение.

        exc (Exception):
            Объект необработанного исключения.

    Returns:
        JSONResponse:
            Ответ с HTTP статусом 500 и сообщением
            об ошибке сервера.
    """
    logger.exception(exc, logger.get_request_info(request))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )


app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_rt) # prefix "/api"


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=int(PORT))
