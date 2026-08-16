"""
Менеджер для работы с метриками мониторинга.

Предоставляет операции для записи и получения метрик агентов,
хранящихся в TimescaleDB через SQLAlchemy.
"""

from datetime import datetime, timedelta, UTC

from sqlalchemy import select, func
from sqlalchemy.sql import Select
from sqlalchemy.ext.asyncio import AsyncSession

from models import MetricsTable
from logger import logger


class MetricsManager:
    """
    Менеджер для выполнения операций с метриками агентов.

    Использует асинхронную SQLAlchemy-сессию для добавления новых
    значений метрик и получения исторических данных за указанный
    временной интервал.
    """

    def __init__(self, session: AsyncSession):
        """
        Инициализирует менеджер метрик.

        Args:
            session (AsyncSession):
                Асинхронная SQLAlchemy-сессия для работы с TimescaleDB.
        """
        self.session = session

    async def create(
        self,
        agent_id: int,
        code: str,
        data: dict[str, float]
    ):
        """
        Создает новую запись метрики для агента.

        Добавляет объект метрики в текущую SQLAlchemy-сессию.
        Фактическая запись в базу данных выполняется при последующем
        commit транзакции.

        Args:
            agent_id (int):
                Уникальный идентификатор агента, отправившего метрику.

            code (str):
                Код метрики.

            data (dict[str, float]):
                Словарь с ключами `percent` и `value` и их значениями соответственно

        Note:
            Метод не выполняет commit самостоятельно. Управление
            транзакцией остается за вызывающим кодом.

        Raises:
            Exception:
                Исключение перехватывается и записывается в лог.
        """
        try:
            incoming_metrics: MetricsTable = MetricsTable(
                agent_id=agent_id,
                code=code,
                data=data
            )
            self.session.add(incoming_metrics)
        except Exception as exc:
            logger.exception(exc)

    async def get_dict_metrics(
        self,
        agent_id: int,
        for_last_seconds: int = 1 * 60
    ) -> list[dict[str, str | float]]:
        """
        Возвращает метрики агента за указанный промежуток времени.

        Получает записи метрик, созданные начиная с текущего момента
        минус указанное количество секунд. Время создания преобразуется
        в строку формата ISO 8601 с миллисекундами и UTC-суффиксом `Z`,
        что позволяет напрямую использовать результат на frontend.

        Args:
            agent_id (int):
                Уникальный идентификатор агента.

            for_last_seconds (int, optional):
                Количество секунд, за которые необходимо получить метрики.
                По умолчанию 60 секунд.

        Returns:
            list[dict[str, str | float]]:
                Список метрик в виде словарей. Каждый элемент содержит:
                    - `code`: код метрики;
                    - `data`: словарь с ключами `percent` и `value`;
                    - `created_at`: время создания в формате
                      `YYYY-MM-DDTHH:MM:SS.mmmZ`.

        Raises:
            Exception:
                Исключение перехватывается и записывается в лог.
        """
        try:
            since = datetime.now(UTC) - timedelta(seconds=for_last_seconds)

            stmt: Select = select(
                MetricsTable.code,
                MetricsTable.data,
                func.to_char(
                    MetricsTable.created_at,
                    'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'
                ).label("created_at")
            ).where(
                MetricsTable.agent_id == agent_id,
                MetricsTable.created_at >= since,
            ).order_by(
                MetricsTable.created_at
            )

            result = await self.session.execute(stmt)

            return [dict(server) for server in result.mappings()]

        except Exception as exc:
            logger.exception(exc)
