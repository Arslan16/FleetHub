"""
Модуль описания SQLAlchemy моделей сервиса Authorize.

Содержит ORM-модели базы данных, используемые для создания таблиц
и взаимодействия с PostgreSQL через SQLAlchemy ORM.

Основные компоненты:
    - Table:
        Базовый класс для всех ORM-моделей сервиса.

    - UsersTable:
        Модель пользователей, содержащая учетные данные и информацию
        о роли пользователя.

Модели используются слоем доступа к данным для хранения и управления
информацией об учетных записях пользователей.
"""

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase


class Table(DeclarativeBase):
    """
    Базовый класс для всех ORM-моделей сервиса.

    Предоставляет общую декларативную основу для создания таблиц
    SQLAlchemy через наследование.
    """
    ...


class UsersTable(Table):
    """
    ORM-модель пользователя сервиса.

    Используется для хранения учетных данных пользователей и информации
    об их правах доступа в системе авторизации.

    Attributes:
        id (int):
            Уникальный идентификатор пользователя в базе данных.

        login (str):
            Логин пользователя, используемый для аутентификации.

        password (str):
            Пароль пользователя, используемый для проверки учетных данных.

        role (str):
            Роль пользователя в системе, определяющая уровень доступа.
    """
    __tablename__: str = "t_users"

    id: Mapped[int] = mapped_column(BigInteger,autoincrement=True, primary_key=True)
    login: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)


__all__: list[str] = [
    "Table",
    "UsersTable"
]
