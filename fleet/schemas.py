from enum import Enum
from pydantic import BaseModel


class UserContext(BaseModel):
    class UserStatuses(Enum):
        client = "client"
        admin = "admin"
    id: int
    role: str


class Server(BaseModel):
    """
    Модель хранящая в себе основные данные о сервере
    """
    domain: str | None = None
    ipv4: str | None = None
    ipv6: str | None = None
    os: str | None = None
    agent_id: int | None = None
    status: str | None = None
