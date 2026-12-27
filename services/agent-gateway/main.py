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

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from sqlalchemy.ext.asyncio import close_all_sessions

from contextlib import asynccontextmanager

from api import api_rt
from config import (
    ASYNC_ENGINE,
    limiter,
    settings
)
from logger import logger
from rmq_manager import RABBITMQ_MANAGER
from utils import (
    cancel_async_task,
    run_outbox_polling,
    run_try_rabbitmq_connection_loop,
    wait_for_engine_connect
)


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

    await wait_for_engine_connect(ASYNC_ENGINE)

    rabbitmq_connection_task: asyncio.Task = asyncio.create_task(run_try_rabbitmq_connection_loop())
    polling_task: asyncio.Task = asyncio.create_task(run_outbox_polling(RABBITMQ_MANAGER, 5))

    logger.info(f"{settings.project_name} запущено!")

    yield

    await cancel_async_task(rabbitmq_connection_task)
    await cancel_async_task(polling_task)
    await RABBITMQ_MANAGER.close()
    await close_all_sessions()
    await ASYNC_ENGINE.dispose()


app: FastAPI = FastAPI(
    lifespan=lifespan,
    root_path=f"/{settings.project_name}"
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
    uvicorn.run(app, host=settings.host, port=settings.port)
