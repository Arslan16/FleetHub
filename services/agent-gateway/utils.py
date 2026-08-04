"""
Модуль с вспомогательными функциями
"""
import asyncio
import uuid

from config import OUTBOX_ASYNC_SESSIONMAKER
from database_utils import OutboxManager
from logger import logger
from models import OutboxTable
from rmq_manager import RabbitMQManager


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


async def run_outbox_polling(
    rmq_manager: RabbitMQManager,
    time_delay: int
):
    while True:
        try:
            async with OUTBOX_ASYNC_SESSIONMAKER() as session:
                manager: OutboxManager = OutboxManager(session)
                if rmq_manager.is_available():
                    last_msgs: list[OutboxTable] = await manager.get_messages(limit=100)
                    for message in last_msgs:
                        result: bool = await rmq_manager.send_message_to_queue(
                            queue_name=message.queue,
                            message=message.payload,
                            agent_id=message.agent_id
                        )
                        if result is True:
                            await manager.delete_message(message.id)
                            await session.commit()
                        else:
                            break
        except Exception as exc:
            logger.exception(exc)
        finally:
            await asyncio.sleep(time_delay)


__all__: list[str] = [
    "generate_token_redis_key",
    "generate_agent_uuid",
    "run_outbox_polling"
]
