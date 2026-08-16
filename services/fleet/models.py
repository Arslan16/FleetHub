"""
Модуль описания SQLAlchemy моделей сервиса Fleet.

Содержит ORM-модели базы данных, используемые для создания таблиц
и взаимодействия с PostgreSQL через SQLAlchemy Async ORM.

Основные компоненты:
    - Table:
        Базовый класс для всех ORM-моделей сервиса.

    - ServerTable:
        Модель серверов, зарегистрированных в Fleet.

    - UsersTable:
        Модель пользователей, связанных с сервисом.

Модели используются слоем доступа к данным для хранения и управления
информацией о серверах и пользователях Fleet.
"""

from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Table(DeclarativeBase, AsyncAttrs):
    """
    Базовый класс для всех ORM-моделей сервиса.

    Предоставляет общую декларативную основу для создания таблиц
    SQLAlchemy и поддержку асинхронной работы через AsyncAttrs.
    """
    ...


class ServerTable(Table):
    """
    ORM-модель зарегистрированного сервера.

    Используется для хранения информации о серверах пользователей,
    подключенных к Fleet.

    Attributes:
        id (int):
            Уникальный идентификатор сервера в базе данных.

        user_id (int):
            Идентификатор пользователя, которому принадлежит сервер.

        domain (str):
            Доменное имя сервера.

        ipv4 (str):
            IPv4 адрес сервера.

        ipv6 (str):
            IPv6 адрес сервера.

        os (str):
            Операционная система сервера.

        agent_id (str):
            Идентификатор установленного агента на сервере.

        status (str):
            Текущее состояние сервера.

        created_at (datetime):
            Дата и время добавления сервера в систему.
    """
    __tablename__: str = "t_servers"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    domain: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    ipv4: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    ipv6: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    os: Mapped[str] = mapped_column(String, nullable=True)
    agent_id: Mapped[str] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=True)
    cpu_cores: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    cpu_max_frequency_ghz: Mapped[float | None] = mapped_column(Float, nullable=True)
    ram_total_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    disk_total_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class UsersTable(Table):
    """
    ORM-модель пользователя сервиса.

    Хранит локальную информацию о пользователях,
    полученную после авторизации через внешний сервис.

    Attributes:
        id (int):
            Уникальный идентификатор пользователя.

        role (str):
            Роль пользователя в системе, определяющая его права доступа.
    """
    __tablename__: str = "t_users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)


__all__: list[str] = [
    "Table",
    "ServerTable",
    "UsersTable"
]
