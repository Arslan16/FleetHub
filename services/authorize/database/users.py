"""
Модуль управления данными пользователей сервиса Authorize.

Содержит менеджер для работы с ORM-моделью UsersTable:
- проверка существования пользователей;
- создание учетных записей;
- проверка корректности пароля;
- получение пользователей по логину.

Использует асинхронную работу с PostgreSQL через SQLAlchemy AsyncSession.
"""
import asyncio

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import insert, select, exists
from sqlalchemy.sql import Insert, Select
from sqlalchemy.ext.asyncio import AsyncSession

from schemas import UserContext
from models import UsersTable
from logger import logger


class UsersManager:
    def __init__(self, session: AsyncSession = None):
        self.hasher: PasswordHasher = PasswordHasher()
        self.session: AsyncSession = session

    async def is_user_exists(
        self,
        login: str
    ):
        """
        Проверяет наличие пользователя по логину

        Args:
            login (str): Логин пользователя

        Returns:
            result (bool): Результат проверки. В случае ошибки выполнения возвращает `True` для предотвращения\n
            регистрации существующего пользователя
        """
        try:
            stmt = select(
                exists().where(
                    UsersTable.login == login
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"login": login})
            return True # Чтоб не было регистраций, пока есть ошибки

    async def create_user(
        self,
        login: str,
        password: str,
        role: str = UserContext.UserRoles.client.value
    ) -> int | None:
        """
        Создает нового пользователя с введенными данными

        Args:
            login (str): Логин нового пользователя
            password (str): Исходный пароль пользователя (Хэшируется перед записью в бд)

        Returns:
            result (int): Идентификатор созданного пользователя или None в случае ошибки
        """
        try:
            hashed_password: str = await asyncio.to_thread(self.hasher.hash, password)
            stmt: Insert = insert(
                UsersTable
            ).values(
                login=login,
                password=hashed_password,
                role=role
            ).returning(
                UsersTable.id
            )
            user_id = await self.session.scalar(stmt)
            return user_id
        except Exception as exc:
            logger.exception(exc, {"login": login, "role": role})

    async def is_password_correct(
        self,
        login: str,
        password: str
    ) -> bool:
        """
        Проверяет корректность пароля пользователя и при необходимости обновляет его хэш.

        Args:
            login (str): Логин пользователя.
            password (str): Пароль для проверки.

        Returns:
            result (bool): `True`, если пароль корректен, иначе `False`.
        """
        user = await self.get_user_by_login(login)

        if user is None:
            return False

        try:
            is_correct = await asyncio.to_thread(
                self.hasher.verify,
                user.password,
                password
            )

            if is_correct and self.hasher.check_needs_rehash(user.password):
                new_hash = await asyncio.to_thread(
                    self.hasher.hash,
                    password
                )

                user.password = new_hash
                await self.session.commit()

            return True

        except VerifyMismatchError:
            return False

    async def get_user_by_login(
        self,
        login: str
    ) -> UsersTable | None:
        """
        Извлекает id пользователя по его логину. (Без проверок пароля)

        Args:
            login (str): Логин пользователя

        Returns:
            result (UsersTable | None): Модель с данными о пользователе или None. В случае ошибки - None
        """
        try:
            stmt: Select = select(
                UsersTable
            ).where(
                UsersTable.login == login
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc, {"login": login})
            return None


__all__: list[str] = [
    "UsersManager"
]
