"""

"""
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
            incoming_metrics = MetricsTable(
                agent_id=agent_id,
                code=code,
                value=value
            )
            self.session.add(incoming_metrics)
        except Exception as exc:
            logger.exception(exc)
