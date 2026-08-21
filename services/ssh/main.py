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
import debugpy
import uvicorn

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from api import api_rt
from config import (
    SSH_MANAGER,
    PROJECT_NAME,
    HOST,
    PORT,
    limiter
)
from logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    debugpy.listen(("0.0.0.0", 5678))

    yield

    await SSH_MANAGER.close_all()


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
