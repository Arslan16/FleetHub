"""
Модуль описания Pydantic моделей используемых в API

Доступные модели:
    - UserContext
    - LoginDataModel
"""
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel
from pydantic.types import StringConstraints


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

    login: str
    """Логин пользователя"""


class LoginDataModel(BaseModel):
    """
    Модель данных для входа

    Attributes:
        login (str): login пользователя (Минимум 5 символов. Максимум 50)
        password (str): пароль пользователя (Минимум 5 символов)
    """
    login: Annotated[str, StringConstraints(min_length=5, max_length=50)]
    """Логин пользователя. Минимум 5 символом. Максимум 50"""

    password: Annotated[str, StringConstraints(min_length=5)]
    """Пароль пользователя. Минимум 5 символов"""


__all__: list[str] = [
    "UserContext",
    "LoginDataModel"
]
