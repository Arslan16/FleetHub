"""
Модуль управления данными агентов сервиса Agent Gateway.

Содержит менеджер для работы с ORM-моделью AgentTable:
- проверка существования регистрационных токенов;
- создание записей агентов;
- проверка наличия зарегистрированных агентов.

Использует асинхронную работу с PostgreSQL через SQLAlchemy AsyncSession.
"""
from sqlalchemy import select, exists, delete
from sqlalchemy.sql import Select, Delete
from sqlalchemy.ext.asyncio import AsyncSession

from logger import logger
from models import AgentTable


class AgentManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def is_token_exists(
        self,
        token: str
    ) -> bool:
        """
        Проверяет наличие токена в базе данных

        Args:
            token (str): Регистрационный токен агента

        Returns:
            result (bool): Результат проверки. В случае Ошибки возвращает `True` для предотвращения регистраций
        """
        try:
            stmt: Select = select(
                exists().where(
                    AgentTable.token == token
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return True # Чтоб не было лишних регистраций и ошибок

    async def create_agent(
        self,
        token: str,
        server_id: int,
        user_id: int
    ) -> int | None:
        """
        Создает запись об агенте в базе данных

        Args:
            token (str): Авторизационный токен агента
            server_id (int): Идентификатор сервера из сервиса `fleet`
            user_id (int): Идентификатор пользователя из сервиса `authorize`

        Returns:
            result (int | None): Идентификатор созданного агента или `None` если произошла ошибка
        """
        try:
            incoming_agent: AgentTable = AgentTable(
                token=token,
                server_id=server_id,
                user_id=user_id
            )
            self.session.add(incoming_agent)
            await self.session.commit()
            await self.session.refresh(incoming_agent)
            return incoming_agent.id
        except Exception as exc:
            await self.session.rollback()
            logger.exception(exc)
            return None

    async def is_agent_exists(
        self,
        server_id: int,
        token: str
    ) -> bool:
        """
        Проверяет наличие агента в базе данных

        Args:
            server_id (int): Идентификатор сервера
            token (str): Авторизационный токен агента

        Returns:
            result (bool): Результат проверки. В случае Ошибки возвращает `True` для предотвращения регистраций
        """
        try:
            stmt: Select = select(
                exists(
                    AgentTable.id
                ).where(
                    (AgentTable.server_id == server_id) | (AgentTable.token == token)
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return True

    async def get_agent_by_token(
        self,
        token: str
    ) -> AgentTable | None:
        """
        Извлекает полную информацию об агенте по его токену

        Args:
            token (str): Авторизационный токен агента

        Returns:
            result (AgentTable | None): Модель с информацией об агенте или `None`
        """
        try:
            stmt: Select = select(
                AgentTable
            ).where(
                AgentTable.token == token
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return None

    async def get_agent_by_server_id(
        self,
        server_id: int
    ) -> AgentTable | None:
        """
        Извлекает полную информацию об агенте по идентификатору сервера

        Args:
            server_id (int): Идентификатор сервера

        Returns:
            result (AgentTable | None): Модель с информацией об агенте или `None`
        """
        try:
            stmt: Select = select(
                AgentTable
            ).where(
                AgentTable.server_id == server_id
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return None

    async def is_user_agent_owner(
        self,
        server_id: int,
        user_id: int
    ) -> bool:
        """
        Проверяет, является ли пользователь владельцем агента на сервере с переданным server_id

        Args:
            server_id (int): Идентификатор сервера
            user_id (int): Идентификатор пользователя

        Returns:
            result (bool): Результат проверки. `False` в случае ошибки
        """
        try:
            stmt: Select = select(
                exists(
                    AgentTable.id
                ).where(
                    (AgentTable.server_id == server_id) &
                    (AgentTable.user_id == user_id)
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return False

    async def revoke_agent_by_server_id(
        self,
        server_id: int,
        user_id: int
    ) -> bool:
        """
        Удаляет агента по server_id и user_id

        Args:
            server_id (int): Уникальный идентификатор сервера
            user_id (int): Идентификатор пользователя

        Returns:
            result (bool): `True` если всё прошло без ошибок. `False` в случае ошибки
        """
        try:
            stmt: Delete = delete(
                AgentTable
            ).where(
                (AgentTable.server_id == server_id) &
                (AgentTable.user_id == user_id)
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(exc)
            return False

    async def delete_agent_by_server_id(
        self,
        server_id: int
    ) -> bool:
        try:
            stmt: Delete = delete(
                AgentTable
            ).where(
                AgentTable.server_id == server_id
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(exc)
            return False
