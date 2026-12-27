from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker
from hypothesis import HealthCheck
from hypothesis import strategies as st

from config import settings
from schemas import Server, ServerInfoFromAgent


my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}

test_engine: AsyncEngine = create_async_engine(
    settings.database_url
)
test_async_sessionmaker = async_sessionmaker(test_engine)

# Single Data Factories
random_text_factory=st.text(
    alphabet=st.characters(categories=("Ll", "Lu", "Nd")),
    min_size=6,
    max_size=100
)
random_integers_factory=st.integers(0, 100000)

server_id_factory=random_integers_factory
agent_id_factory = st.uuids().map(str)
ipv4_factory = st.ip_addresses(v=4).map(str)
ipv6_factory = st.ip_addresses(v=6).map(str)
domain_factory = st.from_regex(r"[a-z]{3,20}\.(com|ru|net)", fullmatch=True)

# Pydantic Models Factories
server_factory = st.builds(
    Server,
    domain=domain_factory,
    ipv4=ipv4_factory,
    ipv6=ipv6_factory,
    os=random_text_factory,
    agent_id=agent_id_factory,
    status=random_text_factory
)

server_info_from_agent_factory = st.builds(
    ServerInfoFromAgent,
    os=random_text_factory,
    ram_total=random_integers_factory,
    disk_total=random_integers_factory,
    cpu_cores=random_integers_factory,
    cpu_max_frequency=st.floats(0.0, 5.0)
)
