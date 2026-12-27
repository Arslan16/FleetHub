"""
Модуль конфигурации сервиса Agent Gateway.

Содержит типизированную схему настроек приложения на основе pydantic-settings,
загружаемую из переменных окружения и файла `.env`, а также инициализацию
основных инфраструктурных компонентов.

Модуль отвечает за:
- валидацию и загрузку настроек из переменных окружения;
- настройку подключения к PostgreSQL через SQLAlchemy Async Engine;
- создание фабрик асинхронных сессий базы данных для FastAPI и Outbox;
- настройку параметров запуска FastAPI приложения;
- инициализацию ограничения частоты запросов через SlowAPI;
- настройку подключения к Redis и RabbitMQ;
- конфигурацию взаимодействия с внешними сервисами;
- настройку отправки логов в Logstash.

Конфигурация сервиса выполняется через переменные окружения, что позволяет
использовать единый код приложения в различных окружениях:
локальная разработка, Docker Compose и Kubernetes.
"""
import json

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from redis.asyncio import Redis
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    async_sessionmaker,
    create_async_engine
)


class Settings(BaseSettings):
    """
    Схема настроек сервиса Agent Gateway.

    Значения читаются из переменных окружения (и файла `.env` в рабочей
    директории). Обязательные поля должны быть заданы явно — при их
    отсутствии или некорректном формате приложение завершится ошибкой
    валидации сразу при старте.

    Attributes:
        project_name (str): Имя сервиса (префикс root_path и поле service в логах).
        db_host (str): Хост PostgreSQL.
        db_port (int): Порт PostgreSQL.
        db_name (str): Имя базы данных.
        db_user (str): Пользователь базы данных.
        db_password (SecretStr): Пароль базы данных.
        host (str): Хост, на котором запускается FastAPI (env `APP_HOST`).
        port (int): Порт, на котором запускается FastAPI (env `APP_PORT`).
        logstash_host (str | None): Хост Logstash для отправки логов.
        logstash_port (int): Порт Logstash.
        rate_limit (str): Допустимая частота запросов к сервису.
        authorize_service_url (str): Адрес сервиса авторизации.
        fleet_service_url (str): Адрес сервиса Fleet.
        fleet_shared_secret (SecretStr): Общий секрет для вызовов Fleet.
        redis_host (str): Хост Redis.
        redis_port (int): Порт Redis.
        rabbitmq_host (str): Хост RabbitMQ.
        rabbitmq_port (int): Порт RabbitMQ.
        rabbitmq_user (str): Пользователь RabbitMQ.
        rabbitmq_password (SecretStr): Пароль RabbitMQ.
        rabbitmq_metrics_queue (str): Наименование очереди метрик.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    project_name: str = "agent-gateway"

    db_host: str = Field(min_length=1)
    db_port: int = Field(ge=1, le=65535)
    db_name: str = Field(min_length=1)
    db_user: str = Field(min_length=1)
    db_password: SecretStr = Field(min_length=1)

    host: str = Field(default="localhost", validation_alias="APP_HOST")
    port: int = Field(default=8001, ge=1, le=65535, validation_alias="APP_PORT")

    logstash_host: str | None = None
    logstash_port: int = Field(default=5000, ge=1, le=65535)

    rate_limit: str = "1/1second"

    authorize_service_url: str = Field(min_length=1)
    fleet_service_url: str = Field(min_length=1)
    fleet_shared_secret: SecretStr = Field(min_length=1)

    redis_host: str = Field(min_length=1)
    redis_port: int = Field(default=6379, ge=1, le=65535)

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = Field(default=5672, ge=1, le=65535)
    rabbitmq_user: str = Field(min_length=1)
    rabbitmq_password: SecretStr = Field(min_length=1)
    rabbitmq_metrics_queue: str = Field(min_length=1)

    @property
    def database_url(self) -> str:
        """
        Собирает строку подключения к PostgreSQL из полей настроек.

        Returns:
            str: DSN для асинхронного драйвера asyncpg.
        """
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        ).render_as_string(hide_password=False)


@lru_cache
def get_settings() -> Settings:
    """
    Возвращает кэшированный экземпляр настроек.

    Returns:
        Settings: Валидированный объект настроек сервиса.
    """
    return Settings()


settings: Settings = get_settings()
"""Единственный экземпляр настроек сервиса Agent Gateway"""


ASYNC_ENGINE: AsyncEngine = create_async_engine(
    url=settings.database_url,
    pool_pre_ping=True,
    future=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False)
)
"Асинхронный движок для соединения с базой данных"

FASTAPI_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для FastAPI асинхронная фабрика сессий БД. При вызове создает сессию"

OUTBOX_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для Outbox асинхронная фабрика сессий БД. При вызове создает сессию"

limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

REDIS: Redis = Redis(host=settings.redis_host, port=settings.redis_port, decode_responses=True)
"Экземпляр подключения к redis"


__all__: list[str] = [
    "Settings",
    "get_settings",
    "settings",
    "ASYNC_ENGINE",
    "FASTAPI_ASYNC_SESSIONMAKER",
    "OUTBOX_ASYNC_SESSIONMAKER",
    "limiter",
    "REDIS"
]
