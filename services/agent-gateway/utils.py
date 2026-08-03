"""
Модуль с вспомогательными функциями
"""
import uuid


def generate_token_redis_key(
    user_id: int,
    server_id: int
) -> str:
    """
    Генерирует ключ Redis для хранения токена регистрации агента.

    Args:
        user_id (int): Идентификатор пользователя, которому принадлежит сервер.
        server_id (int): Идентификатор сервера для регистрации агента.

    Returns:
        str: Уникальный ключ Redis в формате
        `registration-agent-token:{user_id}:{server_id}`.
    """
    return f"registration-agent-token:{user_id}:{server_id}"


def generate_agent_uuid() -> str:
    """
    Генерирует уникальный идентификатор агента на основе UUID4.

    Returns:
        str: UUID4 без разделителей в шестнадцатеричном формате.
    """
    return uuid.uuid4().hex


__all__: list[str] = [
    "generate_token_redis_key",
    "generate_agent_uuid"
]
