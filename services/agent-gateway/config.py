"""
Модуль конфигурации сервиса Agent Gateway.

Содержит централизованные настройки приложения, загружаемые из переменных
окружения, а также инициализацию основных инфраструктурных компонентов.

Модуль отвечает за:
- настройку подключения к PostgreSQL через SQLAlchemy Async Engine;
- создание фабрики асинхронных сессий базы данных для FastAPI;
- настройку параметров запуска FastAPI приложения;
- инициализацию ограничения частоты запросов через SlowAPI;
- настройку подключения к Redis;
- конфигурацию взаимодействия с внешними сервисами;
- настройку отправки логов в Logstash.

Конфигурация сервиса выполняется через переменные окружения, что позволяет
использовать единый код приложения в различных окружениях:
локальная разработка, Docker Compose и Kubernetes.
"""
import os
import json

from redis.asyncio import Redis
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    async_sessionmaker,
    create_async_engine
)


PROJECT_NAME: str = "agent-gateway"
"Имя проекта для создания веб путей (root_path)"

DB_HOST = os.getenv("DB_HOST")
"Хост на котором находится база данных"

DB_PORT = os.getenv("DB_PORT")
"Порт базы данных"

DB_NAME = os.getenv("DB_NAME")
"Имя базы данных"

DB_USER = os.getenv("DB_USER")
"Имя пользователя базы данных"

DB_PASSWORD = os.getenv("DB_PASSWORD")
"Пароль к базе данных"

DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
"Собираемая из переменных окружения строка подключения к базе данных"

ASYNC_ENGINE: AsyncEngine = create_async_engine(
    url=DATABASE_URL,
    pool_pre_ping=True,
    future=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False)
)
"Асинхронный движок для соединения с базой данных"

FASTAPI_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для FastAPI асинхронная фабрика сессий БД. При вызове создает сессию"

OUTBOX_ASYNC_SESSIONMAKER = async_sessionmaker(ASYNC_ENGINE, expire_on_commit=False)
"Специализированная для Outbox асинхронная фабрика сессий БД. При вызове создает сессию"

HOST: str = os.getenv("APP_HOST", "localhost")
"Хост на котором будет запускаться FastAPI, по умолчанию 'localhost'"

PORT: int = int(os.getenv("APP_PORT", "8001"))
"Порт на котором будет запускаться FastAPI, по умолчанию 8001"

limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

RATE_LIMIT: str = "1/1second"
"Допустимая частота запросов к сервисам"

LOGSTASH_HOST: str = os.getenv("LOGSTASH_HOST")
"Хост (контейнер) в котором запущен logstash для отправки логов"

LOGSTASH_PORT: int = int(os.getenv("LOGSTASH_PORT", "5000"))
"Пор на котором котором запущен logstash для отправки логов"

AUTHORIZE_SERVICE_URL: str = os.getenv("AUTHORIZE_SERVICE_URL")
"Адрес сервиса авторизации для провекри jwt"

FLEET_SERVICE_URL: str = os.getenv("FLEET_SERVICE_URL")
"Адрес сервиса серверов"

REDIS_HOST: str = os.getenv("REDIS_HOST")
"Наименование хоста редиса"

REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
"Порт на котором находится редис"

REDIS: Redis = Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
"Экземпляр подключения к redis"

FLEET_SHARED_SECRET: str = os.getenv("FLEET_SHARED_SECRET")
"Токен для авторизации между сервисами fleet и agent-gateway"


__all__: list[str] = [
    "PROJECT_NAME",
    "DATABASE_URL",
    "ASYNC_ENGINE",
    "FASTAPI_ASYNC_SESSIONMAKER",
    "OUTBOX_ASYNC_SESSIONMAKER",
    "HOST",
    "PORT",
    "limiter",
    "RATE_LIMIT",
    "LOGSTASH_HOST",
    "LOGSTASH_PORT",
    "AUTHORIZE_SERVICE_URL",
    "FLEET_SERVICE_URL",
    "REDIS_HOST",
    "REDIS_PORT",
    "REDIS"
]
