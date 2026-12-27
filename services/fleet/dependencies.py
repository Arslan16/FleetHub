"""
Модуль зависимостей FastAPI сервиса

Содержит общие зависимости для API:
    - работа с асинхронной сессией базы данных;
    - получение менеджеров пользователей и серверов;
    - аутентификация и синхронизация данных пользователя через сервис авторизации;
"""
from collections.abc import AsyncGenerator

from fastapi import Depends, Request, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession

from config import FASTAPI_ASYNC_SESSIONMAKER, settings
from database import UsersManager, ServersManager
from http_client import HTTP
from schemas import UserContext
from logger import logger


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


async def authenticate_user(request: Request) -> UserContext:
    """
    Запрашивает у сервиса авторизации проверку JWT и возвращает данные о пользователе.
    Используется как зависимость в эндпоинтах сервиса заявок.

    Args:
        request (Request): Текущий HTTP запрос

    Raises:
        HTTPException:
            - 503: если сервис авторизации не доступен
            - 502: если сервис авторизации вернул некорректный ответ или в нем нет данных
            - Иные ошибки которые вернул сервис авторизации с дублированием `status_code` и `detail`

    Returns:
        context (UserContext): Информация о пользователе
    """
    resp = await HTTP.authorize_user(request.cookies)

    if resp.status_code == status.HTTP_200_OK:
        try:
            data = resp.json()
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Invalid response from auth service"
            ) from exc

        if data.get("ok", False) is True:
            if "id" in data and "role" in data:
                return UserContext(id=data['id'], role=data['role'])
        else:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Malformed response from auth service"
            )

    try:
        error_data = resp.json()
        detail = error_data.get("detail", "Authentication failed")
    except ValueError:
        detail = "Authentication failed"

    raise HTTPException(status_code=resp.status_code, detail=detail)


async def auto_upsert_user(
    request: Request,
    user: UserContext = Depends(authenticate_user),
    users_manager: UsersManager = Depends(get_users_manager)
):
    """
    UPdate or inSERT пользователя (Создание или обновление существующего)

    Args:
        request (Request): Текущий HTTP запрос
        user (UserContext): Информация о пользователе
        users_manager (UsersManager): Менеджер для управления пользователями
    """
    try:
        await users_manager.upsert_user(user.id, user.role)
    except Exception as exc:
        logger.exception(
            exc,
            {
                "request": logger.get_request_info(request),
                "user_id": user.id,
                "role": user.role
            }
        )


async def get_servers_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[ServersManager]:
    """
    Создает менеджера серверов на каждый запрос

    Args:
        session (AsyncSession): Асинхронная сессия `sqlalchemy`

    Yields:
        manager (ServersManager): Менеджер по управлению серверами
    """
    try:
        yield ServersManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


async def authenticate_service(
    authorization: str | None = Header(default=None),
) -> None:
    """
    Проверяет авторизацию межсервисного запроса.

    Args:
        authorization: Заголовок Authorization с общим секретом сервиса.

    Raises:
        HTTPException: Если переданные сервисные credentials некорректны.
    """
    expected = f"Bearer {settings.agent_gateway_shared_secret.get_secret_value()}"

    if authorization != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid service credentials",
        )


__all__: list[str] = [
    "async_session_generator",
    "get_users_manager",
    "authenticate_user",
    "auto_upsert_user",
    "get_servers_manager"
]
