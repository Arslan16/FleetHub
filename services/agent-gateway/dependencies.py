"""
Модуль зависимостей FastAPI сервиса

Содержит общие зависимости для API:
    - работа с асинхронной сессией базы данных;
    - получение менеджеров пользователей и агентов;
    - аутентификация и синхронизация данных пользователя через сервис авторизации;
    - работа с Redis.
"""
import httpx

from collections.abc import AsyncGenerator

from redis.asyncio import Redis
from fastapi import Depends, Request, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession

from config import (
    FASTAPI_ASYNC_SESSIONMAKER,
    AUTHORIZE_SERVICE_URL,
    FLEET_SERVICE_URL,
    REDIS
)
from database_utils import UsersManager, AgentManager, OutboxManager
from logger import logger
from models import AgentTable
from rmq_manager import RabbitMQManager, RABBITMQ_MANAGER
from schemas import UserContext, ServerId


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
    auth_service_url = f"{AUTHORIZE_SERVICE_URL}/api/check"

    async with httpx.AsyncClient() as client:
        try:
            resp: httpx.Response = await client.post(auth_service_url, cookies=request.cookies)
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authorization service unavailable"
            ) from exc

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
) -> None:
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


async def get_agent_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[AgentManager]:
    """
    Создает менеджера агентов на каждый запрос

    Args:
        session (AsyncSession): Асинхронная сессия `sqlalchemy`

    Yields:
        manager (AgentManager): Менеджер по управлению агентами
    """
    try:
        yield AgentManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


def get_redis() -> Redis:
    """
    Передает экземпляр async Redis для использования как зависимости

    Returns:
        redis (redis.asyncio.Redis): Экземпляр redis
    """
    return REDIS


async def authenticate_agent(
    raw_header: str | None = Header(alias="Authorization"),
    manager: AgentManager = Depends(get_agent_manager),
) -> AgentTable:
    """
    Проверяет авторизацию агента по заголовку Authorization.

    Args:
        raw_header: Содержимое заголовка Authorization.
        manager: Менеджер агентов.

    Raises:
        HTTPException:
            - 400: Некорректный формат токена.
            - 401: Агент не авторизован.
            - 500: Внутренняя ошибка сервера.

    Returns:
        AgentTable: Авторизованный агент.
    """
    try:
        if raw_header is None:
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Authorization header is missing",
            )

        if not raw_header.startswith("Bearer "):
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Invalid authorization scheme",
            )

        token: str = raw_header.removeprefix("Bearer ")
        default_uuid_hex_lenght: int = 32

        if len(token) != default_uuid_hex_lenght:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Bad token",
            )

        if not await manager.is_token_exists(token):
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Agent not found",
            )

        agent: AgentTable = await manager.get_agent_by_token(token)
        if agent is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Agent Not Found. (Endpoint exists)")
        return agent
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception(exc)
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Internal Server Error",
        ) from exc


async def get_rabbitmq_manager() -> RabbitMQManager:
    """
    Returns:
        manager (RabbitMQManager): Менеджер RabbitMQ
    """
    return RABBITMQ_MANAGER


async def get_outbox_manager(
    session: AsyncSession = Depends(async_session_generator)
) -> AsyncGenerator[OutboxManager]:
    """
    Создает менеджера таблицы outbox на каждый запрос

    Args:
        session (AsyncSession): Асинхронная сессия `sqlalchemy`

    Yields:
        manager (OutboxManager): Менеджер по управлению агентами
    """
    try:
        yield OutboxManager(session)
        await session.commit()   # фиксируем все изменения
    except Exception:
        await session.rollback() # откатываем при ошибке
        raise
    finally:
        await session.close()


async def check_server_ownership(
    request: Request,
    data: ServerId,
    user: UserContext = Depends(authenticate_user),
) -> bool:
    """
    Проверяет через сервис Fleet, существует ли сервер
    и принадлежит ли он текущему пользователю.

    Args:
        request: Текущий HTTP-запрос.
        data: Идентификатор сервера.
        user: Текущий авторизованный пользователь.

    Returns:
        UserContext: Пользователь, прошедший проверку.

    Raises:
        HTTPException:
            - 403: сервер принадлежит другому пользователю;
            - 404: сервер не найден;
            - 502: Fleet вернул некорректный ответ;
            - 503: сервис Fleet недоступен.
    """
    fleet_service_url = f"{FLEET_SERVICE_URL}/api/check-ownership"

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                fleet_service_url,
                json={
                    "id": data.id
                },
                cookies=request.cookies
            )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Fleet service unavailable",
        ) from exc

    if resp.status_code == status.HTTP_200_OK:
        return user

    if resp.status_code in (
        status.HTTP_403_FORBIDDEN,
        status.HTTP_404_NOT_FOUND,
    ):
        raise HTTPException(
            status_code=resp.status_code,
            detail=resp.json().get("detail"),
        )

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Invalid response from Fleet service",
    )


__all__: list[str] = [
    "async_session_generator",
    "get_users_manager",
    "authenticate_user",
    "auto_upsert_user",
    "get_agent_manager",
    "get_redis",
    "authenticate_agent",
    "get_rabbitmq_manager",
    "get_outbox_manager",
    "check_server_ownership"
]
