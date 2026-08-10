from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, Double, Index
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


class MetricsTable(Table):
    __tablename__ = "t_metrics"

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    agent_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)
    value: Mapped[float] = mapped_column(Double)
    labels: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    __table_args__ = (
        Index(
            "ix_metrics_agent_created_at",
            "agent_id",
            "created_at",
        ),
        Index(
            "ix_code_created_at",
            "code",
            "created_at",
        ),
        Index(
            "ix_metrics_labels",
            "labels",
            postgresql_using="gin",
        ),
    )


__all__: list[str] = [
    "Table",
    "UsersTable",
    "MetricsTable"
]
