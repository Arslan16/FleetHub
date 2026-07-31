import uuid

from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, UUID as SQLAlchemyUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Table(DeclarativeBase, AsyncAttrs):
    """Базовый класс для создания таблиц в бд через наследование"""
    ...


class AgentTable(Table):
    __tablename__: str = "t_agents"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    uuid: Mapped[uuid.UUID] = mapped_column(SQLAlchemyUUID(as_uuid=True), unique=True)
    server_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class UsersTable(Table):
    __tablename__: list[str] = "t_users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role: Mapped[str] = mapped_column(String, nullable=False)
