"""
Модуль конфигурации сервиса ssh.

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

from slowapi import Limiter
from slowapi.util import get_remote_address

from ssh_manager import SSHManager


PROJECT_NAME: str = "ssh"
"Имя проекта для создания веб путей (root_path)"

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

SSH_MANAGER: SSHManager = SSHManager()
"Глобальный SSH менеджер. Хранит и управляет соединениями ssh"


__all__: list[str] = [
    "PROJECT_NAME",
    "HOST",
    "PORT",
    "limiter",
    "RATE_LIMIT",
    "LOGSTASH_HOST",
    "LOGSTASH_PORT",
    "AUTHORIZE_SERVICE_URL",
    "SSH_MANAGER"
]
