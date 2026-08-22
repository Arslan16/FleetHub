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


class ResourceMetric(BaseModel):
    """
    Метрики использования системного ресурса.
    """

    percent: float
    """Процент использования ресурса."""

    value: float
    """Текущее значение метрики."""


class Heartbeat(BaseModel):
    """
    Текущие метрики системных ресурсов агента.
    """

    cpu: ResourceMetric
    """Метрики использования процессора."""

    ram: ResourceMetric
    """Метрики использования оперативной памяти."""

    disk: ResourceMetric
    """Метрики использования дискового пространства."""


class RabbitMQQueueData(BaseModel):
    """
    Данные о метриках агента, полученные из очереди RabbitMQ.
    """

    agent_id: int
    """Идентификатор агента."""

    metrics: Heartbeat
    """Текущие метрики системных ресурсов агента."""


class AgentMetricsRequest(BaseModel):
    """
    Параметры запроса метрик сервера за определенный промежуток времени.
    """

    id: int
    """Идентификатор сервера."""

    for_last_seconds: int
    """Количество последних секунд, за которые необходимо получить метрики."""


class ServerId(BaseModel):
    """
    Идентификатор сервера.
    """

    id: int
    """Уникальный идентификатор сервера."""
