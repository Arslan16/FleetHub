"""
Модуль управления данными агентов сервиса Agent Gateway.

Содержит менеджер для работы с ORM-моделью AgentTable:
- проверка существования регистрационных токенов;
- создание записей агентов;
- проверка наличия зарегистрированных агентов.

Использует асинхронную работу с PostgreSQL через SQLAlchemy AsyncSession.
"""
from sqlalchemy import select, exists
from sqlalchemy.sql import Select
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
        Проверяет наличие токена(uuid) в базе данных

        Args:
            token (str): Регистрационный токен агента

        Returns:
            result (bool): Результат проверки. В случае Ошибки возвращает `True` для предотвращения регистраций
        """
        try:
            stmt: Select = select(
                exists(AgentTable.uuid)
            ).where(
                AgentTable.uuid == token
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return True # Чтоб не было лишних регистраций и ошибок

    async def create_agent(
        self,
        token: str,
        server_id: int
    ) -> int | None:
        """
        Создает запись об агенте в базе данных

        Args:
            token (str): Авторизационный токен агента
            server_id (int): Идентификатор сервера из сервиса `fleet`
            user_id (int): Идентификатор пользователя из сервиса `authorize`
        """
        try:
            incoming_agent: AgentTable = AgentTable(
                uuid=token,
                server_id=server_id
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
                    (AgentTable.server_id == server_id) | (AgentTable.uuid == token)
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(exc)
            return True
