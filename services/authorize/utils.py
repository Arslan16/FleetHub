"""
Модуль вспомогательных функций для работы с JWT токенами.

Содержит функции создания и проверки токенов авторизации,
используемых для аутентификации пользователей в сервисе Authorize.

Модуль использует централизованную конфигурацию JWT_SECRET и JWT_EXP_TIME
для генерации и валидации токенов.
"""
import asyncio
import asyncpg
import jwt
import jwt.exceptions
from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine
from fastapi.exceptions import HTTPException

from config import JWT_SECRET, JWT_EXP_TIME
from logger import logger


def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
) -> str:
    """
    Создает JWT токен

    Args:
        data (dict): данные которые необходимо зашифровать
        expires_delta (datetime.timedelta): Время жизни токена
    """
    to_encode = data.copy()
    expire = datetime.now() + (expires_delta or timedelta(minutes=JWT_EXP_TIME))
    to_encode.update({"exp": int(expire.timestamp())})
    jwt_obj = jwt.JWT()
    jwk_obj = jwt.jwk.OctetJWK(JWT_SECRET.encode())
    return jwt_obj.encode(to_encode, jwk_obj, alg="HS256")


def decode_access_token(token: str):
    """
    Дешифрует JWT токен, созданный функцией create_access_token

    Args:
        token (str): JWT токен

    Returns:
        dict: Полезная нагрузка токена

    Raises:
        HTTPException: Если токен невалидный или просроченный
    """
    try:
        # Декодируем токен с использованием того же секрета
        jwt_obj = jwt.JWT()
        jwk_obj = jwt.jwk.OctetJWK(JWT_SECRET.encode())
        payload = jwt_obj.decode(token, jwk_obj, algorithms=["HS256"])

        # Проверяем expiration time
        exp_timestamp = payload.get("exp")
        if exp_timestamp is None:
            raise jwt.exceptions.JWTException("Missing expiration time")

        # Проверяем не просрочен ли токен
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        if datetime.now() > exp_datetime:
            raise jwt.exceptions.JWTException("Token expired")

        return payload

    except jwt.exceptions.JWTException as exc:
        logger.exception(exc, {"token": token})
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(exc)}") from exc
    except Exception as exc:
        logger.exception(exc, {"token": token})
        raise HTTPException(status_code=401, detail="Invalid token") from exc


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


__all__: list[str] = [
    "create_access_token",
    "decode_access_token",
    "wait_for_engine_connect"
]
