from hypothesis import HealthCheck
from hypothesis import strategies as st
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from config import DATABASE_URL
from schemas import Server


my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}

engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"ssl": False}
)

test_async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# Single Data Factories
random_text_factory=st.text(
    alphabet=st.characters(categories=("Ll", "Lu", "Nd")),
    min_size=6,
    max_size=100
)
server_id_factory=st.integers(0, 100000)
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
