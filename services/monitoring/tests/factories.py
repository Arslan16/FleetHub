from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncEngine
from hypothesis import HealthCheck
from hypothesis import strategies as st

from config import settings


my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}

server_id_factory=st.integers(0, 100000)

test_engine: AsyncEngine = create_async_engine(
    settings.database_url
)
test_async_sessionmaker = async_sessionmaker(test_engine)
