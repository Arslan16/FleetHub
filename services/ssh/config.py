"""
Модуль конфигурации сервиса SSH.

Содержит типизированную схему настроек приложения на основе pydantic-settings,
загружаемую из переменных окружения и файла `.env`, а также инициализацию
основных инфраструктурных компонентов.

Модуль отвечает за:
- валидацию и загрузку настроек из переменных окружения;
- настройку параметров запуска FastAPI приложения;
- инициализацию ограничения частоты запросов через SlowAPI;
- конфигурацию взаимодействия с внешними сервисами;
- настройку отправки логов в Logstash;
- создание глобального SSH менеджера.

Конфигурация сервиса выполняется через переменные окружения, что позволяет
использовать единый код приложения в различных окружениях:
локальная разработка, Docker Compose и Kubernetes.
"""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from slowapi import Limiter
from slowapi.util import get_remote_address

from ssh_manager import SSHManager


class Settings(BaseSettings):
    """
    Схема настроек сервиса SSH.

    Значения читаются из переменных окружения (и файла `.env` в рабочей
    директории). Обязательные поля должны быть заданы явно — при их
    отсутствии или некорректном формате приложение завершится ошибкой
    валидации сразу при старте.

    Attributes:
        project_name (str): Имя сервиса (префикс root_path и поле service в логах).
        host (str): Хост, на котором запускается FastAPI (env `APP_HOST`).
        port (int): Порт, на котором запускается FastAPI (env `APP_PORT`).
        logstash_host (str | None): Хост Logstash для отправки логов.
        logstash_port (int): Порт Logstash.
        rate_limit (str): Допустимая частота запросов к сервису.
        authorize_service_url (str): Адрес сервиса авторизации.
        fleet_service_url (str): Адрес сервиса Fleet.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    project_name: str = "ssh"

    host: str = Field(default="localhost", validation_alias="APP_HOST")
    port: int = Field(default=8001, ge=1, le=65535, validation_alias="APP_PORT")

    logstash_host: str | None = None
    logstash_port: int = Field(default=5000, ge=1, le=65535)

    rate_limit: str = "1/1second"

    authorize_service_url: str = Field(min_length=1)
    fleet_service_url: str = Field(min_length=1)


@lru_cache
def get_settings() -> Settings:
    """
    Возвращает кэшированный экземпляр настроек.

    Returns:
        Settings: Валидированный объект настроек сервиса.
    """
    return Settings()


settings: Settings = get_settings()
"""Единственный экземпляр настроек сервиса SSH"""


limiter: Limiter = Limiter(key_func=get_remote_address)
"""Ограничитель запросов для FastAPI для предотварщения спама и флуда"""

SSH_MANAGER: SSHManager = SSHManager()
"Глобальный SSH менеджер. Хранит и управляет соединениями ssh"


__all__: list[str] = [
    "Settings",
    "get_settings",
    "settings",
    "limiter",
    "SSH_MANAGER"
]
