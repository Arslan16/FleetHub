"""
Модуль для реализации взаимодействия с RabbitMQ

Основные компоненты:
    - RabbitMQCredentials: Модель с авторизационными данными необходимыми для работы менеджера
    - RabbitMQManager: Класс для работы с RabbitMQ, содержит методы отправки сообщения в очередь, подключения и прочее.
"""
import asyncio
import aio_pika
import aiormq
import os
import json

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from logger import logger


@dataclass
class RabbitMQCredentials:
    """
    Параметры подключеня к RabbitMQ:
    Args:
        host (str): Хост на котором запущено rmq (Например `127.0.0.1`)
        port (int): Порт на котором хостится rmq (Например `5672`)
        login (str): Логин пользователя (Например `guest`)
        password (str): Пароль пользователя (Например `guest`)
    """
    host: str
    port: int
    login: str
    password: str

    def to_connection_params(self) -> dict:
        return {
            "host": self.host,
            "port": self.port,
            "login": self.login,
            "password": self.password,
        }

    def to_url(self) -> str:
        return f"amqp://{self.login}:{self.password}@{self.host}:{self.port}"


class RabbitMQManager:
    """
    Менеджер управления RabbitMQ

    Args:
        credintails (RabbitMQCredentails): Авторизационные данные
    """
    def __init__(self, credintails: RabbitMQCredentials):
        self.credintails: RabbitMQCredentials = credintails
        self.connection: aio_pika.RobustConnection | None = None
        self.channel: aio_pika.Channel | None = None

    async def send_message_to_queue(
        self,
        queue_name: str,
        message: str | dict | list | Any,
        agent_id: int,
        durable: bool = True
    ) -> bool:

        if not self.channel:
            raise RuntimeError("RabbitMQ is not connected")

        try:
            await self.channel.declare_queue(
                queue_name,
                durable=durable
            )

            await self.channel.default_exchange.publish(
                aio_pika.Message(
                    body=json.dumps(message).encode(),
                    delivery_mode=(
                        aio_pika.DeliveryMode.PERSISTENT
                        if durable
                        else aio_pika.DeliveryMode.NOT_PERSISTENT
                    )
                ),
                routing_key=queue_name
            )
            return True
        except Exception as exc:
            logger.exception(exc, {"queue": queue_name, "agent_id": agent_id})
            return False

    async def register_callback_on_queue(
        self,
        queue_name: str,
        callback: Callable,
        durable: bool = True  # Дополнительные параметры
) -> aio_pika.queue.ConsumerTag:
        connection = None
        try:
            async with await aio_pika.connect_robust(
                    host=self.credintails.host,
                    port=self.credintails.port,
                    login=self.credintails.login,
                    password=self.credintails.password,
                    loop=asyncio.get_event_loop()
                ) as connection, await connection.channel() as channel:
                # Объявление очереди (опционально, но рекомендуется)
                queue = await channel.declare_queue(queue_name, durable=durable)
                logger.info(f"Callback {callback.__name__} зарегестрирован на очередь {queue_name}")
                return await queue.consume(callback)
        except Exception as e:
            logger.error(e)
            if connection:
                await connection.close()

    async def connect(self):
        self.connection = await aio_pika.connect_robust(
            host=self.credintails.host,
            port=self.credintails.port,
            login=self.credintails.login,
            password=self.credintails.password
        )
        self.channel = await self.connection.channel()
        return self

    async def close(self):
        if self.channel and not self.channel.is_closed:
            await self.channel.close()
        if self.connection and not self.connection.is_closed:
            await self.connection.close()

    async def drop_queue(
        self,
        queue_name: str,
        if_unused: bool = True,
        if_empty: bool = True
    ):
        try:
            if self.channel:
                queue = await self.channel.declare_queue(queue_name, passive=True)
                await queue.delete(
                    if_unused=if_unused,
                    if_empty=if_empty
                )
        except aiormq.exceptions.ChannelNotFoundEntity as exc:
            logger.error(exc)
        except Exception as exc:
            logger.error(exc)

    def is_available(self) -> bool:
        """
        Проверяет доступность подключения к RabbitMQ.

        Returns:
            bool: True если соединение и канал активны.
        """
        return (
            self.connection is not None
            and not self.connection.is_closed
            and self.channel is not None
            and not self.channel.is_closed
        )


RABBITMQ_CREDINTAILS: RabbitMQCredentials = RabbitMQCredentials(
    host=os.getenv("RABBITMQ_HOST", "localhost"),
    port=int(os.getenv("RABBITMQ_PORT", "5672")),
    login=os.getenv("RABBITMQ_USER"),
    password=os.getenv("RABBITMQ_PASSWORD")
)
"Авторизационные данные для RabbitMQ"

RABBITMQ_MANAGER: RabbitMQManager = RabbitMQManager(RABBITMQ_CREDINTAILS)
"Глобальный RabbitMQ менеджер для управления очередями и отправки сообщений"

RABBITMQ_METRICS_QUEUE: str = os.getenv("RABBITMQ_METRICS_QUEUE")
"Наименование очереди для отправки метрик"


__all__: list[str] = [
    "RabbitMQCredentials",
    "RabbitMQManager",
    "RABBITMQ_CREDINTAILS",
    "RABBITMQ_MANAGER",
    "RABBITMQ_METRICS_QUEUE"
]
