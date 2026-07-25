from enum import Enum
from pydantic import BaseModel


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class ServerId(BaseModel):
    """Модель для выдачи полной информации о сервере по ID"""
    id: int


class Server(BaseModel):
    """
    Модель хранящая в себе основные данные о сервере
    """
    domain: str | None = None
    ipv4: str | None = None
    ipv6: str | None = None
    os: str | None = None
    agent_id: str | None = None
    status: str | None = None


class UpdateServer(BaseModel):
    """
    Модель для обновления информации о сервере
    """
    id: int
    domain: str
    ipv4: str
    ipv6: str
    agent_id: str | None


server_model_json: dict = {
    "fields": [
        {
            "name": "domain",
            "type": "text",
            "label": "Домен",
            "required": False
        },
        {
            "name": "ipv4",
            "type": "text",
            "label": "IPv4 адрес",
            "required": True
        },
        {
            "name": "ipv6",
            "type": "text",
            "label": "IPv6 адрес",
            "required": False
        },
        {
            "name": "agent_id",
            "type": "text",
            "label": "Идентификатор агента",
            "required": False
        }
    ]
}
"Хранит в себе список полей и их свойства для отправлки на фронтенд"
