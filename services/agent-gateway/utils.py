"""
Модуль с вспомогательными функциями
"""
import asyncio
import asyncpg
import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.exc import OperationalError
from aiormq import AMQPConnectionError

from config import OUTBOX_ASYNC_SESSIONMAKER
from database import OutboxManager
from logger import logger
from models import OutboxTable
from rmq_manager import RabbitMQManager, RABBITMQ_MANAGER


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


async def run_try_rabbitmq_connection_loop():
    """
    Ожидает доступность RabbitMQ и выполняет повторные попытки подключения.

    При недоступности RabbitMQ функция циклически вызывает метод подключения
    менеджера RabbitMQ с интервалом в 2 секунды до тех пор, пока соединение
    не будет установлено.

    Raises:
        AMQPConnectionError: Перехватывается внутри функции. Ошибка
            логируется, после чего выполняется повторная попытка подключения.
    """
    while not RABBITMQ_MANAGER.is_available():
        try:
            await RABBITMQ_MANAGER.connect()
        except AMQPConnectionError as exc:
            logger.exception(exc)
            await asyncio.sleep(2)


async def run_outbox_polling(
    rmq_manager: RabbitMQManager,
    time_delay: int
):
    """
    Запускает фоновый цикл обработки сообщений Outbox.\n\n

    Периодически получает из базы данных до 100 необработанных сообщений,\n
    отправляет их в RabbitMQ и удаляет из Outbox только успешно отправленные\n
    сообщения.\n
    Ошибки, возникшие во время обработки сообщений, перехватываются\n
    и записываются в лог. После каждой итерации, включая итерацию\n
    с ошибкой, выполнение приостанавливается на `time_delay` секунд.\n

    Args:
        rmq_manager (RabbitMQManager):
            Менеджер для проверки доступности RabbitMQ и отправки сообщений.
        time_delay (int):
            Задержка в секундах между итерациями обработки Outbox.
    """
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


async def cancel_async_task(task: asyncio.Task | None):
    """
    Отменяет переданную асинхронную задачу и ожидает её завершения.\n
    Штатная ошибка `asyncio.CancelledError`, возникающая в результате\n
    отмены задачи, перехватывается и выводится в стандартный вывод.\n

    Args:
        task (asyncio.Task | None):
            Асинхронная задача, которую необходимо отменить. Если передано
            значение `None` или объект, не являющийся `asyncio.Task`, функция
            ничего не выполняет.
    """
    if isinstance(task, asyncio.Task):
        task.cancel()
        try:
            await task
        except asyncio.CancelledError as exc:
            print(exc)


async def wait_for_engine_connect(
    engine: AsyncEngine,
    timeout: int = 30
) -> None:
    """
    Ожидание и проверка соединения с базой данных в бесконечном цикле

    Args:
        engine (AsyncEngine): Асинхронный движок sqlalchemy который нужно подключить
        timeout (int): В течение какого времени пытаться подключиться к бд

    Raises:
        TimeoutError: Если БД так и не стала ответила на подключение в течение `timeout`
    """
    deadline = asyncio.get_running_loop().time() + timeout
    while True:
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return
        except (
            OSError,
            asyncpg.CannotConnectNowError,
            asyncpg.ConnectionDoesNotExistError,
            ConnectionResetError,
            OperationalError
        ) as exc:
            if asyncio.get_running_loop().time() >= deadline:
                raise TimeoutError("Database did not become available") from exc

            await asyncio.sleep(1)


__all__: list[str] = [
    "generate_token_redis_key",
    "generate_agent_uuid",
    "run_outbox_polling",
    "wait_for_engine_connect"
]
