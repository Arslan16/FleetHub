"""
Модуль описания Pydantic моделей используемых в API

Доступные модели:
    - UserContext
    - ServerId
    - ServerUserInfo
    - RegisterAgent
"""
from enum import StrEnum

from pydantic import BaseModel


class UserContext(BaseModel):
    """
    Контекст текущего пользователя, полученный после авторизации.

    Используется для передачи информации о пользователе между сервисами
    и проверки прав доступа внутри сервиса агентов.
    """

    class UserRoles(StrEnum):
        """
        Возможные роли пользователей системы.
        """

        client = "client"
        admin = "admin"

    id: int
    """Уникальный идентификатор пользователя."""

    role: UserRoles
    """Роль пользователя в системе."""

class HeartbeatPercentage(BaseModel):
    cpu_percent: float
    ram_percent: float
    disk_percent: float


class RabbitMQQueueData(BaseModel):
    agent_id: int
    metrics: HeartbeatPercentage


class AgentMetricsRequest(BaseModel):
    id: int
    for_last_seconds: int


class ServerId(BaseModel):
    id: int
