"""
Модуль зависимостей FastAPI сервиса

Содержит общие зависимости для API:
    - Проверка `jwt` токена из `cookie` запроса;
    - работа с асинхронной сессией базы данных;
    - получение менеджеров пользователей;
"""
import jwt
import jwt.exceptions

from collections.abc import AsyncGenerator

from fastapi import Request, Depends, status
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession


from config import FASTAPI_ASYNC_SESSIONMAKER
from database_utils import UsersManager
from schemas import UserContext
from logger import logger
from utils import decode_access_token


def get_current_user(request: Request) -> UserContext:
    """
    Получает и проверяет JWT токен из cookie текущего запроса.
    Используется как зависимость для получения информации о текущем пользователе
    внутри сервисов, работающих с авторизованными пользователями.

    Args:
        request (Request): Текущий HTTP запрос, содержащий JWT токен в cookie `access_token`.

    Raises:
        HTTPException:
            - 400: если JWT токен отсутствует в cookies.
            - 401: если JWT токен недействителен, поврежден или содержит неполные данные.

    Returns:
        context (UserContext): Информация о текущем пользователе,
        полученная из payload JWT токена.
    """
    token = request.cookies.get("access_token")
    if not token:
        logger.error("Авторизационный токен не обнаружен!", data=logger.get_request_info(request))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing token"
        )

    try:
        payload = decode_access_token(token)
        user_id: int | None = payload.get("id")
        user_role: str | None = payload.get("role")
        user_login: str | None = payload.get("login")

        if user_id is None\
        or user_role is None\
        or user_login is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        logger.info(
            "Проверка авторизации успешна!",
            data={
                "request": logger.get_request_info(request),
                "user_id": user_id,
                "role": user_role,
                "login": user_login
            }
        )
        return UserContext(id=user_id, role=user_role, login=user_login)
    except jwt.exceptions.JWTException as exc:
        logger.exception(exc, logger.get_request_info(request))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        ) from exc


async def async_session_generator() -> AsyncGenerator[AsyncSession]:
    """
    Генератор сессии с базой данных. Одна сессия на 1 запрос

    Yields:
        session (AsyncSession): Асинхронная сессия с бд
    """
    async with FASTAPI_ASYNC_SESSIONMAKER() as session:
        yield session


async def get_users_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[UsersManager]:
    """
    Создает менеджера пользователей на каждый запрос.

    Args:
        session (AsyncSession): Асинхронная сессия SQLAlchemy.

    Yields:
        UsersManager: Менеджер пользователей, использующий переданную сессию.

    Raises:
        Exception: Любая ошибка внутри транзакции приводит к rollback.
    """
    try:
        yield UsersManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


__all__: list[str] = [
    "get_current_user",
    "async_session_generator",
    "get_users_manager"
]
