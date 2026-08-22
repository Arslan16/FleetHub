"""
Модуль зависимостей FastAPI сервиса

Содержит единственную зависимость - получение ssh менеджера
"""
from logger import logger

from config import SSH_MANAGER
from ssh_manager import SSHManager


def get_ssh_manager() -> SSHManager:
    """
    Returns:
        manager (SSHManager): Менеджер SSH
    """
    try:
        return SSH_MANAGER
    except Exception as exc:
        logger.exception(exc)


__all__: list[str] = [
    "get_ssh_manager"
]
