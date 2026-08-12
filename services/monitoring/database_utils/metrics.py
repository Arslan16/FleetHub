"""

"""
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func
from sqlalchemy.sql import Select
from sqlalchemy.ext.asyncio import AsyncSession

from models import MetricsTable
from logger import logger


class MetricsManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        agent_id: int,
        code: str,
        value: float
    ):
        try:
            incoming_metrics: MetricsTable = MetricsTable(
                agent_id=agent_id,
                code=code,
                value=value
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
        
        """
        try:
            since = datetime.now(timezone.utc) - timedelta(seconds=for_last_seconds)
            stmt: Select = select(
                MetricsTable.code,
                MetricsTable.value,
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
