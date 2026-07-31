from sqlalchemy.ext.asyncio import AsyncSession


class AgentManager:
    def __init__(self, session: AsyncSession):
        self.session = session

