import asyncio
import asyncpg
import aio_pika

from aiormq import AMQPConnectionError
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine

from config import RABBITMQ_ASYNC_SESSIONMAKER
from database import MetricsManager
from logger import logger
from rmq_manager import RABBITMQ_MANAGER, RABBITMQ_METRICS_QUEUE
from schemas import RabbitMQQueueData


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


async def accept_metrics(
    message: aio_pika.IncomingMessage
):
    """
    Обрабатывает сообщение с метриками агента из RabbitMQ.

    Сообщение валидируется через RabbitMQQueueData, после чего каждая
    метрика агента сохраняется в базе данных через MetricsManager.
    Обработка сообщения и транзакция базы данных выполняются в рамках
    одного контекста.

    Args:
        message (aio_pika.IncomingMessage): Входящее сообщение RabbitMQ с сериализованными метриками.

    Raises:
        asyncio.CancelledError: Если обработка была отменена во время
            завершения приложения.
        Exception: Если произошла ошибка валидации сообщения, сохранения
            метрик или фиксации транзакции.
    """
    try:
        async with message.process(), RABBITMQ_ASYNC_SESSIONMAKER() as session:
            manager = MetricsManager(session)

            rmq_data: RabbitMQQueueData = RabbitMQQueueData.model_validate_json(message.body)

            for code, data in rmq_data.metrics.model_dump().items():
                await manager.create(
                    agent_id=rmq_data.agent_id,
                    code=code,
                    data=data,
                )
            await session.commit()
    except asyncio.CancelledError:
        # Фоновые таски могут быть отменены при shutdown loop
        logger.warning("Callback on_message был отменён")
        raise

    except Exception as exc:
        # Любые другие ошибки при обработке сообщения
        logger.exception(exc)
        raise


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


async def register_callback_on_metrics_queue():
    """
    Устанавливает подключение к RabbitMQ и регистрирует обработчик очереди метрик.
    """
    await run_try_rabbitmq_connection_loop()
    await RABBITMQ_MANAGER.register_callback_on_queue(RABBITMQ_METRICS_QUEUE, accept_metrics)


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
