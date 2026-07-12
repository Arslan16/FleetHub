from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Table(DeclarativeBase, AsyncAttrs):
    """Базовый класс для создания таблиц в бд через наследование"""
    ...


class ServerTable(Table):
    __tablename__: str = "t_servers"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    domain: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    ipv4: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    ipv6: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    os: Mapped[str] = mapped_column(String, nullable=True)
    agent_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class UsersTable(Table):
    __tablename__: list[str] = "t_users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)
