import json
import os

from pathlib import Path

from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine


CURRENT_DIR: Path = Path(__file__).resolve().parent
"Абсолютный путь к текущей папке"

PROJECT_NAME: str = "authorize"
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

JWT_SECRET: int = os.getenv("JWT_SECRET", "localhost")
"Соль для шифрования jwt"

JWT_EXP_TIME: int = int(os.getenv("JWT_EXP_TIME", "1800"))
"Срок на который выдается jwt токен"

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
