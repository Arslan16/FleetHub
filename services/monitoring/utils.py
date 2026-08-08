import asyncio
from aiormq import AMQPConnectionError

from rmq_manager import RABBITMQ_MANAGER
from logger import logger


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
