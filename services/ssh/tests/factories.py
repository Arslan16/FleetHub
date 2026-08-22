"""
Тестовые фабрики данных для сервиса ssh.
"""
from hypothesis import HealthCheck
from hypothesis import strategies as st


my_hypothesis_settings = {
    "max_examples": 3,
    "derandomize": False,
    "deadline": None,
    "suppress_health_check": [HealthCheck.function_scoped_fixture, HealthCheck.too_slow],
}

name_factory = st.text(
    alphabet=st.characters(categories=("Ll", "Lu", "Nd")),
    min_size=4,
    max_size=16,
)
"""Случайные имена файлов/директорий без спецсимволов."""
