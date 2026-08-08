"""
Модуль описания SQLAlchemy моделей сервиса Agent Gateway.

Содержит ORM-модели базы данных, используемые для создания таблиц
и взаимодействия с PostgreSQL через SQLAlchemy Async ORM.

Основные компоненты:
    - Table:
        Базовый класс для всех ORM-моделей сервиса.

    - AgentTable:
        Модель зарегистрированных агентских клиентов.

    - UsersTable:
        Модель пользователей, связанных с сервисом.

    - OutboxTable:
        Модель сообщений, которые необходимо отправить в RabbitMQ когда тот станет доступен

Модели используются слоем доступа к данным для хранения и управления
состоянием объектов Agent Gateway.
"""
import uuid

from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, UUID
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Table(DeclarativeBase, AsyncAttrs):
    """
    Базовый класс для всех ORM-моделей сервиса.

    Предоставляет общую декларативную основу для создания таблиц
    SQLAlchemy и поддержку асинхронной работы через AsyncAttrs.
    """
    ...


class AgentTable(Table):
    """
    ORM-модель зарегистрированного агентского клиента.

    Используется для хранения информации об агентах,
    подключенных к Agent Gateway.

    Attributes:
        id (int):
            Уникальный числовой идентификатор записи в базе данных.

        token (uuid.UUID):
            Уникальный идентификатор агента, используемый для внешней
            идентификации клиента.

        server_id (int):
            Идентификатор сервера, связанного с агентом.

        created_at (datetime):
            Дата и время регистрации агента.
    """
    __tablename__: str = "t_agents"

    id: Mapped[int] = mapped_column(BigInteger,autoincrement=True, primary_key=True)
    token: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    server_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class UsersTable(Table):
    """
    ORM-модель пользователя сервиса.

    Хранит локальную информацию о пользователях,
    полученную после успешной авторизации через внешний сервис.

    Attributes:
        id (int):
            Уникальный идентификатор пользователя.

        role (str):
            Роль пользователя в системе, определяющая его права доступа.
    """
    __tablename__: str = "t_users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)


class OutboxTable(Table):
    """
    ORM-модель сообщений, которые необходимо отправить в RabbitMQ

    Attributes:
        id (uuid.UUID):
            Уникальный идентификатор сообщения

        agent_id (int):
            Идентификатор агента из таблицы `t_agents`

        payload (dict):
            JSON с информацией для отправки в RabbitMQ

        queue (str):
            Наименование очереди в RabbitMQ

        created_at (datetime):
            Дата и время создания сообщения
    """
    __tablename__: str = "t_outbox"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid7, primary_key=True)
    agent_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    queue: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


__all__: list[str] = [
    "Table",
    "AgentTable",
    "UsersTable",
    "OutboxTable"
]
