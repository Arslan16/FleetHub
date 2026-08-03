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

Модели используются слоем доступа к данным для хранения и управления
состоянием объектов Agent Gateway.
"""
import uuid

from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, UUID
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

        uuid (uuid.UUID):
            Уникальный идентификатор агента, используемый для внешней
            идентификации клиента.

        server_id (int):
            Идентификатор сервера, связанного с агентом.

        created_at (datetime):
            Дата и время регистрации агента.
    """
    __tablename__: str = "t_agents"

    id: Mapped[int] = mapped_column(BigInteger,autoincrement=True,primary_key=True)
    uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),unique=True)
    server_id: Mapped[int] = mapped_column(BigInteger,unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.now)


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

    id: Mapped[int] = mapped_column(BigInteger,primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)


__all__: list[str] = [
    "Table",
    "AgentTable",
    "UsersTable"
]
