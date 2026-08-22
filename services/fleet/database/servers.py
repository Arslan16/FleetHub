"""
Модуль управления данными серверов сервиса Fleet.

Содержит менеджер для работы с ORM-моделью ServerTable:
- создание записей серверов;
- проверка существования серверов;
- получение информации о серверах пользователя;
- обновление и удаление серверов;
- проверка принадлежности сервера пользователю.

Использует асинхронную работу с PostgreSQL через SQLAlchemy AsyncSession.
"""
from sqlalchemy import Delete, Select, Update, delete, exists, func, select, update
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
            status (str | None): Статус сервера (Онлайн, выключен и др.)

        Returns:
            server (ServerTable | None): Созданная запись или None в случае ошибки
        """
        try:
            incoming_server: ServerTable = ServerTable(
                user_id=user_id,
                domain=domain,
                ipv4=ipv4,
                ipv6=ipv6,
                os=os,
                status=status
            )
            self.session.add(incoming_server)
            await self.session.commit()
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
                ).where(
                    (ServerTable.user_id == user_id) & (ServerTable.ipv4 == ipv4)
                )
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
                ).where(
                    (ServerTable.user_id == user_id) & (ServerTable.ipv6 == ipv6)
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc
            )
            return True # Для избежания дублирования данных

    async def get_list(
        self,
        user_id: int
    ) -> list[ServerTable]:
        """
        Возвращает список серверов которые есть у пользователя с определенным id

        Args:
            user_id (int): Идентификатор пользователя

        Returns:
            result( list[dict] ): список словарей
        """
        try:
            stmt: Select = select(
                ServerTable.id,
                ServerTable.domain,
                ServerTable.ipv4,
                ServerTable.ipv6,
                ServerTable.os,
                ServerTable.status,
                func.to_char(
                    ServerTable.created_at,
                    'HH24:MI:SS DD.MM.YYYY'
                ).label("created_at")
            ).where(
                ServerTable.user_id == user_id
            )
            result = await self.session.execute(stmt)
            return list(result.all())
        except Exception as exc:
            logger.exception(
                exc
            )
            return []

    async def get_server_by_id(
        self,
        server_id: int
    ) -> ServerTable | None:
        """
        Получает информацию о сервере по его идентификатору.

        Args:
            server_id (int): Идентификатор сервера.

        Returns:
            result (ServerTable | None): Данные сервера или None в случае ошибки.
        """
        try:
            stmt: Select = select(
                ServerTable.id,
                ServerTable.domain,
                ServerTable.ipv4,
                ServerTable.ipv6,
                ServerTable.os,
                ServerTable.status,
                ServerTable.cpu_cores,
                ServerTable.cpu_max_frequency_ghz,
                ServerTable.ram_total_bytes,
                ServerTable.disk_total_bytes,
                func.to_char(
                    ServerTable.created_at,
                    'HH24:MI:SS DD.MM.YYYY'
                ).label("created_at")
            ).where(
                ServerTable.id == server_id
            )
            result = await self.session.execute(stmt)
            return result.first()
        except Exception as exc:
            logger.exception(
                exc
            )

    async def is_user_server_owner(
        self,
        user_id: int,
        server_id: int
    ) -> bool:
        """
        Проверяет является ли пользователь владельцем сервера

        Args:
            user_id (int): Идентификатор пользователя
            server_id (int): Идентификатор сервера

        Returns:
            result (bool): Результат проверки. В случае ошибки возвращает `False`
        """
        try:
            stmt: Select = select(
                exists().where(
                    (ServerTable.id == server_id) &
                    (ServerTable.user_id == user_id)
                )
            )
            return await self.session.scalar(stmt)
        except Exception as exc:
            logger.exception(
                exc
            )
            return False

    async def update_server(
        self,
        user_id: int,
        server_id: int,
        domain: str | None = None,
        ipv4: str | None = None,
        ipv6: str | None = None,
    ):
        """
        Обновляет данные о сервере

        Args:
            user_id (int): Идентификатор пользователя
            server_id (int): Идентификатор сервера
            domain (str | None): Домен сервера
            ipv4 (str | None): IP адрес версии 4
            ipv6 (str | None): IP адрес версии 6

        Returns:
            result (bool): Результат обновления. В случае ошибки возвращает `False`
        """
        try:
            stmt: Update = update(
                ServerTable
            ).where(
                (ServerTable.id == server_id) & (ServerTable.user_id == user_id)
            ).values(
                domain=domain,
                ipv4=ipv4,
                ipv6=ipv6
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(
                exc
            )
            return False

    async def delete_server(
        self,
        user_id: int,
        server_id: int
    ):
        """
        Обновляет данные о сервере

        Args:
            user_id (int): Идентификатор пользователя
            server_id (int): Идентификатор сервера

        Returns:
            result (bool): `True` если ошибок не возникло, иначе `False
        """
        try:
            stmt: Delete = delete(
                ServerTable
            ).where(
                (ServerTable.id == server_id) & (ServerTable.user_id == user_id)
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(
                exc
            )
            return False

    async def update_server_system_info_by_server_id(
        self,
        server_id: int,
        os: str,
        ram_total: int,
        disk_total: int,
        cpu_cores: int,
        cpu_max_frequency: int
    ) -> bool:
        """
        Обновляет системную информацию о сервере.

        Args:
            server_id (int): Идентификатор сервера.
            os (str): Операционная система сервера.
            ram_total (int): Общий объем оперативной памяти в байтах.
            disk_total (int): Общий объем дискового пространства в байтах.
            cpu_cores (int): Количество ядер процессора.
            cpu_max_frequency (int): Максимальная частота процессора в гигагерцах.

        Returns:
            result (bool): Результат обновления. В случае ошибки возвращает `False`.
        """
        try:
            stmt: Update = update(
                ServerTable
            ).where(
                ServerTable.id == server_id
            ).values(
                os=os,
                ram_total_bytes=ram_total,
                disk_total_bytes=disk_total,
                cpu_cores=cpu_cores,
                cpu_max_frequency_ghz=cpu_max_frequency
            )
            await self.session.execute(stmt)
            return True
        except Exception as exc:
            logger.exception(exc)
            return False


__all__: list[str] = [
    "ServersManager"
]
