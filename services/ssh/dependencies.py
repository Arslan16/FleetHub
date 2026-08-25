"""
Модуль зависимостей FastAPI сервиса

Содержит единственную зависимость - получение ssh менеджера
"""
from fastapi import WebSocket, status, HTTPException, Depends
from starlette.requests import HTTPConnection
from logger import logger

from config import SSH_MANAGER
from ssh_manager import SSHManager
from schemas import UserContext, SSHCredentials
from http_client import HTTP


def get_ssh_manager() -> SSHManager:
    """
    Returns:
        manager (SSHManager): Менеджер SSH
    """
    try:
        return SSH_MANAGER
    except Exception as exc:
        logger.exception(exc)


async def authenticate_user(connection: HTTPConnection) -> UserContext:
    """
    Запрашивает у сервиса авторизации проверку JWT и возвращает данные о пользователе.
    Используется как зависимость в эндпоинтах сервиса заявок.

    Args:
        connection (HTTPConnection): Текущий HTTP запрос

    Raises:
        HTTPException:
            - 503: если сервис авторизации не доступен
            - 502: если сервис авторизации вернул некорректный ответ или в нем нет данных
            - Иные ошибки которые вернул сервис авторизации с дублированием `status_code` и `detail`

    Returns:
        context (UserContext): Информация о пользователе
    """
    resp = await HTTP.authorize_user(connection.cookies)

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


async def get_ssh_credentials(
    websocket: WebSocket,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
) -> SSHCredentials:
    await websocket.accept()
    config = await websocket.receive_json()
    return ssh_manager.decrypt_credentials(
        config["credentials"],
    )


__all__: list[str] = [
    "authenticate_user",
    "get_ssh_manager"
]
