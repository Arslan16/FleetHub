from sqlalchemy import Select, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import ServerTable
from logger import logger


class ServersManager:
    def __init__(self, session: AsyncSession = None):
        self.session = session

    async def create(
        self,
        user_id: int,
        domain: str | None = None,
        ipv4: str | None = None,
        ipv6: str | None = None,
        os: str | None = None,
        agent_id: int | None = None,
        status: str | None = None
    ) -> ServerTable | None:
        """
        Создает запись о новом сервере

        Args:
            user_id (int): Идентификатор пользователя
            domain (str | None): Домен сервера
            ipv4 (str | None): IP адрес версии 4
            ipv6 (str | None): IP адрес версии 6
            os (str | None): Операционная система на сервере
            agent_id (str | None): Идентификатор агента, который установлен на сервере
            status (str | None): Статус сервера (Онлайн, выключен и др.)

        Returns:
            server (ServerTable | None): Созданная запись или None в случае ошибки
        """
        try:
            async with self.session.begin():
                incoming_server: ServerTable = ServerTable(
                    user_id=user_id,
                    domain=domain,
                    ipv4=ipv4,
                    ipv6=ipv6,
                    os=os,
                    agent_id=agent_id,
                    status=status
                )
                self.session.add(incoming_server)
                logger.info(
                    "Создана запись о сервере",
                    {
                        "user_id": user_id,
                        "domain": domain,
                        "ipv4": ipv4,
                        "ipv6": ipv6,
                        "os": os,
                        "agent_id": agent_id,
                        "status": status
                    }
                )
                await self.session.refresh(incoming_server)
                return incoming_server
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "user_id": user_id,
                    "domain": domain,
                    "ipv4": ipv4,
                    "ipv6": ipv6,
                    "os": os,
                    "agent_id": agent_id,
                    "status": status
                }
            )

    async def exists_by_ipv4(
        self,
        user_id: int,
        ipv4: str
    ) -> bool:
        """
        Проверяет наличие сервера по IP версии 4 и ИД пользователя

        Args:
            user_id (int): Идентификатор пользователя
            ipv4 (str | None): IP адрес версии 4

        Returns:
            result (bool): Результат проверки (В случае ошибки возвращает `True`)
        """
        try:
            stmt: Select = select(
                exists(
                    ServerTable.ipv4
                )
            ).where(
                ServerTable.user_id == user_id,
                ServerTable.ipv4 == ipv4
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc
            )
            return True # Для избежания дублирования данных

    async def exists_by_ipv6(
        self,
        user_id: int,
        ipv6: str
    ) -> bool:
        """
        Проверяет наличие сервера по IP версии 4 и ИД пользователя

        Args:
            user_id (int): Идентификатор пользователя
            ipv6 (str | None): IP адрес версии 6

        Returns:
            result (bool): Результат проверки (В случае ошибки возвращает `True`)
        """
        try:
            stmt: Select = select(
                exists(
                    ServerTable.ipv6
                )
            ).where(
                ServerTable.user_id == user_id,
                ServerTable.ipv6 == ipv6
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc
            )
            return True # Для избежания дублирования данных
