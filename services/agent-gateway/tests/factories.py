from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncEngine
from hypothesis import HealthCheck
from hypothesis import strategies as st

from config import settings
from schemas import RegisterAgent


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

random_text_factory=st.text(
    alphabet=st.characters(categories=("Ll", "Lu", "Nd")),
    min_size=6,
    max_size=100
)
random_integers_factory=st.integers(0, 100000)

register_agent_factory = st.builds(
    RegisterAgent,
    token=random_text_factory,
    os=random_text_factory,
    ram_total=random_integers_factory,
    disk_total=random_integers_factory,
    cpu_cores=random_integers_factory,
    cpu_max_frequency=st.floats(0.1, 5.0)
)
