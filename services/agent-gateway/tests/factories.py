from hypothesis import HealthCheck
from hypothesis import strategies as st


my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow]
}

server_id_factory=st.integers(0, 100000)
