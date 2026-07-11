from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Table(DeclarativeBase, AsyncAttrs):
    ...


class ServerTable(Table):
    __tablename__: str = "t_servers"

    id: Mapped[int] = mapped_column(BigInteger, autoincrement=True, primary_key=True)
    hostname: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    os: Mapped[str] = mapped_column(String, nullable=False)
    agent_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
