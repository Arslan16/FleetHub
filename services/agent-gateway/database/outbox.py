"""
Модуль управления outbox записями метрик сервиса Agent Gateway.

Содержит менеджер для работы с ORM-моделью OutboxTable:
- Создание записи в таблице outbox
- Получение записей из таблицы outbox
- Удаление записей из таблицы outbox

Использует асинхронную работу с PostgreSQL через SQLAlchemy AsyncSession.
"""
import uuid

from sqlalchemy import select, delete
from sqlalchemy.sql import Select, Delete
from sqlalchemy.ext.asyncio import AsyncSession

from logger import logger
from models import OutboxTable


class OutboxManager:
    """
    Менеджер для работы с таблицей исходящих сообщений (Outbox).

    Отвечает за создание, получение и удаление сообщений,
    которые должны быть отправлены во внешние системы
    (например, RabbitMQ).

    Args:
        session (AsyncSession): Асинхронная сессия SQLAlchemy.
    """

    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session

    async def create(
        self,
        agent_id: int,
        payload: dict,
        queue: str
    ):
        """
        Создает новое исходящее сообщение в таблице Outbox.

        Сообщение сохраняется в текущей транзакции сессии.
        Фактическая запись в базу данных произойдет после commit.

        Args:
            agent_id (int): Идентификатор агента, создавшего сообщение.
            payload (dict): Данные сообщения.
            queue (str): Название очереди, куда будет отправлено сообщение.

        Returns:
            None: Метод ничего не возвращает.
        """
        try:
            incoming_message: OutboxTable = OutboxTable(
                agent_id=agent_id,
                payload=payload,
                queue=queue
            )
            self.session.add(incoming_message)
        except Exception as exc:
            logger.exception(exc)

    async def get_messages(
        self,
        limit: int | None = None
    ) -> list[OutboxTable]:
        """
        Получает список сообщений из Outbox.

        Используется для получения сообщений, ожидающих отправки
        во внешнюю систему.

        Args:
            limit (int | None): Максимальное количество сообщений.
                Если значение не указано, возвращаются все записи.

        Returns:
            list[OutboxTable]: Список объектов сообщений.
            При возникновении ошибки возвращается пустой список.
        """
        try:
            stmt: Select = select(
                OutboxTable
            )

            if isinstance(limit, int):
                stmt: Select = stmt.limit(limit)

            result = await self.session.scalars(stmt)
            return list(result)
        except Exception as exc:
            logger.exception(exc)
            return []

    async def delete_message(
        self,
        message_id: uuid.UUID
    ) -> None:
        """
        Удаляет сообщение из таблицы Outbox по идентификатору.

        Используется после успешной отправки сообщения
        в брокер сообщений.

        Args:
            message_id (uuid.UUID): Уникальный идентификатор сообщения.

        Returns:
            None: Метод ничего не возвращает.
        """
        try:
            stmt: Delete = delete(
                OutboxTable
            ).where(
                OutboxTable.id == message_id
            )

            await self.session.execute(stmt)

        except Exception as exc:
            logger.exception(exc)
