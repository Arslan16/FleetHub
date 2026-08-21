"""
Модуль описания Pydantic моделей используемых в API

Доступные модели:
    - UserContext
    - ServerId
    - Server
    - UpdateServer
    - server_model_json словарь с описанием полей для создания сервера для фронтенда
"""
from enum import StrEnum

from pydantic import BaseModel


class UserContext(BaseModel):
    """
    Контекст авторизованного пользователя.

    Используется для передачи информации о пользователе между сервисами
    и проверки прав доступа при выполнении операций.
    """

    class UserRoles(StrEnum):
        """
        Возможные роли пользователей в системе.
        """

        client = "client"
        admin = "admin"

    id: int
    """Уникальный идентификатор пользователя."""

    role: str
    """Роль пользователя в системе."""


class ServerId(BaseModel):
    """
    Модель для идентификации сервера по его уникальному идентификатору.

    Используется в запросах, где необходимо получить или изменить данные
    конкретного сервера.
    """

    id: int
    """Уникальный идентификатор сервера."""


class Server(BaseModel):
    """
    Модель, содержащая основные данные сервера.

    Используется для передачи информации о сервере между API и клиентом.
    Поля могут отсутствовать, если сервер еще не полностью зарегистрирован
    или часть информации недоступна.
    """

    domain: str | None = None
    """Доменное имя сервера."""

    ipv4: str | None = None
    """IPv4 адрес сервера."""

    ipv6: str | None = None
    """IPv6 адрес сервера."""

    os: str | None = None
    """Операционная система сервера."""

    status: str | None = None
    """Текущий статус сервера."""


class UpdateServer(BaseModel):
    """
    Модель данных для обновления информации о сервере.

    Используется при изменении параметров уже существующего сервера.
    """

    id: int
    """Уникальный идентификатор сервера."""

    domain: str
    """Доменное имя сервера."""

    ipv4: str
    """IPv4 адрес сервера."""

    ipv6: str
    """IPv6 адрес сервера."""

    agent_id: str | None = None
    """Идентификатор агента, связанного с сервером."""


class ServerInfoFromAgent(BaseModel):
    """
    Модель для обновления ОС сервера (Принятия от agent-gateway ОС на конкретном сервере после регистрации агента)
    """
    id: int
    """Уникальный идентификатор сервера."""

    os: str
    """Название операционной системы"""

    ram_total: int
    """Сколько всего байт оперативной памяти есть в системе"""

    disk_total: int
    """Сколько всего байт на диске"""

    cpu_cores: int
    """Сколько всего логических ядер имеет ЦП"""

    cpu_max_frequency: float
    """Максимальная частота CPU, сообщаемая операционной системой."""


create_server_model_json: dict = {
    "fields": [
        {
            "name": "domain",
            "type": "text",
            "label": "Домен",
            "required": False,
            "editable": True
        },
        {
            "name": "ipv4",
            "type": "text",
            "label": "IPv4 адрес",
            "required": True,
            "editable": True
        },
        {
            "name": "ipv6",
            "type": "text",
            "label": "IPv6 адрес",
            "required": False,
            "editable": True
        }
    ]
}
"""
Описание полей модели сервера и их свойств для динамического отображения
на фронтенде при создании сервера.

Используется клиентской частью приложения для построения интерфейсов создания сервера
"""


overview_server_model_json: dict = {
    "fields": [
        {
            "name": "domain",
            "type": "text",
            "label": "Домен",
            "required": False,
            "editable": True
        },
        {
            "name": "ipv4",
            "type": "text",
            "label": "IPv4 адрес",
            "required": True,
            "editable": True
        },
        {
            "name": "ipv6",
            "type": "text",
            "label": "IPv6 адрес",
            "required": False,
            "editable": True
        },
        {
            "name": "os",
            "type": "text",
            "label": "ОС",
            "required": False,
            "editable": False
        },
                {
            "name": "cpu_cores",
            "type": "text",
            "label": "Количество ядер",
            "required": False,
            "editable": False
        },
                {
            "name": "cpu_max_frequency_ghz",
            "type": "text",
            "label": "Частота ЦП",
            "required": False,
            "editable": False,
            "unit": "GHz"
        },
        {
            "name": "ram_total_bytes",
            "type": "text",
            "label": "Объем ОЗУ",
            "required": False,
            "editable": False,
            "unit": "Byte"
        },
                {
            "name": "disk_total_bytes",
            "type": "text",
            "label": "Объем диска",
            "required": False,
            "editable": False,
            "unit": "Byte"
        },
    ]
}
"""
Описание полей модели сервера и их свойств для динамического отображения
на фронтенде.

Используется клиентской частью приложения для построения интерфейсов
редактирования и отображения информации о сервере.
"""


__all__: list[str] = [
    "UserContext",
    "ServerId",
    "Server",
    "UpdateServer",
    "ServerInfoFromAgent",
    "create_server_model_json",
    "overview_server_model_json"
]
