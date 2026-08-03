"""
Модуль конфигурации и инициализации системы логирования FleetHub.

Предоставляет расширенный логгер на основе Loguru с поддержкой:
- отправки структурированных JSON-логов в Logstash через SocketHandler;
- добавления информации о сервисе, месте вызова и дополнительных данных;
- обработки и сериализации исключений с сохранением контекста ошибки;
- сбора информации о HTTP-запросах FastAPI для последующего анализа.

Основной компонент модуля:
    CustomLogger:
        Обертка над Loguru, предназначенная для унифицированного логирования
        в микросервисной архитектуре FleetHub.

Логи формируются в структурированном виде и содержат:
    - имя сервиса;
    - уровень логирования;
    - сообщение;
    - файл, строку и функцию вызова;
    - дополнительные данные (payload);
    - информацию об исключениях.

Пример использования:
    from logger import logger

    logger.info(
        "Пользователь создан",
        {"user_id": 123}
    )

    try:
        ...
    except Exception as exc:
        logger.exception(exc)

Модуль предполагает использование совместно с Logstash и Elasticsearch
для централизованного сбора и анализа логов всех сервисов FleetHub.
"""

import inspect
import json
import logging

from typing import Any

from fastapi import Request
from loguru import logger as _logger
from logging.handlers import SocketHandler

from config import PROJECT_NAME, LOGSTASH_HOST, LOGSTASH_PORT


class CustomLogger:
    def __init__(
        self,
        service_name: str,
        logstash_host: str,
        logstash_port: int,
        level: int = logging.INFO
    ):
        """
        Args:
            service_name (str): Идентификационное имя сервиса от которого идут логи (Поле `service` в `kibana`)
            logstash_host (str): На какой адрес отправлять логи logstash (Например `http://logstash_container`)
            logstash_port (int): На каком порту расположен logstash
            level (int): Уровень логирования из модуля `logging`
        """
        self.service_name = service_name
        self.level = level
        self.sock_handler = SocketHandler(logstash_host, logstash_port)

        self._logger = _logger
        self._logger.remove()
        self._logger.level(
            "EXCEPTION",
            no=45,
            color="<red>",
            icon="💥"
        )
        self._base = self._logger.bind(service=self.service_name)

        # Добавляем кастомный sink
        self._base.add(self._logstash_sink, level=self.level)

    def _get_call_info(self) -> tuple[str, int | Any, str]:
        """
        Выдает информацию о месте, из которого был вызван логер

        Returns:
            filename (str): Имя файла
            line (int | Any): Номер строки
            function (str): Имя функции
        """
        frame = inspect.currentframe().f_back.f_back
        return frame.f_code.co_filename.split("/")[-1], frame.f_lineno, frame.f_code.co_name

    def _logstash_sink(self, msg) -> None:
        """
        Формирует и отправляет структурированную запись лога в Logstash.

        Получает объект сообщения Loguru, извлекает данные из записи,
        формирует JSON-структуру с информацией о сервисе, уровне лога,
        месте вызова и дополнительным payload, после чего отправляет
        сериализованные данные через SocketHandler.

        Args:
            msg:
                Объект сообщения Loguru Message, содержащий исходную
                запись лога и дополнительные поля из `extra`.
        """
        record = msg.record
        data = {
            "service": self.service_name,
            "level": record["level"].name,
            "message": record["message"],
            "location": record["extra"].get("location", ""),
            "payload": record["extra"].get("payload", {}),
            "payload_raw": json.dumps(record["extra"].get("payload", {}), ensure_ascii=False)
        }
        # Сериализуем в JSON и отправляем в SocketHandler
        try:
            self.sock_handler.send(
                (json.dumps(data, ensure_ascii=False) + "\n").encode()
            )
        except Exception as exc:
            self._logger.error(f"Logstash send error: {exc}")

    def info(self, msg: str, data: dict | None = None) -> None:
        """
        Отправляет в logstash информацию с пометкой `INFO`

        Args:
            msg (str): Основной текст лога, информация о событии
            data (dict | None): Дополнительная полезная информация о событии (payload)
        """
        data = data or {}
        file, line, func = self._get_call_info()
        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}",
        ).info(msg)

    def error(self, err: str, data: dict | None = None):
        """
        Отправляет в logstash информацию с пометкой `ERROR`

        Используется для логирования некорректного поведения и ошибок логики программы

        Для логирования исключений (Exception) используется метод `.exception()`

        Args:
            msg (str): Основной текст лога, информация об ошибке
            data (dict | None): Дополнительная полезная информация о событии (payload)
        """
        data = data or {}
        file, line, func = self._get_call_info()
        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}"
        ).error(err)

    def exception(self, exc: Exception, data: dict | None = None):
        """
        Логирует исключение с расширенной информацией о контексте ошибки.

        Извлекает тип, класс, модуль и цепочку возникновения исключения,
        добавляет эти данные в payload и отправляет структурированный лог
        с уровнем EXCEPTION. Дополнительно сохраняет информацию о месте
        вызова, где произошла обработка ошибки.

        Args:
            exc (Exception):
                Объект исключения, который необходимо записать в лог.

            data (dict | None):
                Дополнительные пользовательские данные, которые будут
                добавлены в payload лога. Если значение не передано,
                создается пустой словарь.

        Payload:
            В итоговую запись лога добавляются следующие поля:
                - type: имя класса исключения;
                - class: полное квалифицированное имя класса;
                - module: модуль, в котором определено исключение;
                - cause: причина исключения из `__cause__`, если существует;
                - context: контекст исключения из `__context__`, если существует;
                - original_error: оригинальная ошибка для исключений,
                  содержащих атрибут `orig`.

        """
        data = data or {}

        exc_type = type(exc)

        data["type"] = exc_type.__name__
        data["class"] = exc_type.__qualname__
        data["module"] = exc_type.__module__
        data["cause"] = str(exc.__cause__) if exc.__cause__ else None
        data["context"] = str(exc.__context__) if exc.__context__ else None

        if hasattr(exc, "orig"):
            data["original_error"] = str(exc.orig)

        file, line, func = self._get_call_info()

        message = f"{exc_type.__name__}: {exc}"

        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}"
        ).log("EXCEPTION", message)

    @staticmethod
    def get_request_info(request: Request) -> dict:
        """
        Собирает полезную информацию о HTTP-запросе для логирования.

        Args:
            request (Request): объект FastAPI Request

        Returns:
            dict: словарь с информацией о запросе
        """
        return {
            "client_ip": request.client.host if request.client else None,
            "client_port": request.client.port if request.client else None,
            "method": request.method,
            "path": request.url.path,
            "full_url": str(request.url),
            "query_params": dict(request.query_params)
        }


logger: CustomLogger = CustomLogger(
    PROJECT_NAME,
    LOGSTASH_HOST,
    LOGSTASH_PORT,
    logging.INFO
)
"""
Глобавльный экземпляр логера сервиса

Methods:
    info(msg: str, data: dict | None) : Логирование событий с текстовым сообщением с пометкой `INFO`
    error(msg: str, data: dict | None) : Логирование ошибок логики (Не исключений) с пометкой `ERROR`
    exception(exc: Exception, data: dict | None): Логирование исключений с пометкой `EXCEPTION`
    get_request_info(request: fastapi.Request): Извлекает полезную информацию из запроса FastAPI в формате `dict`
"""

__all__: list[str] = [
    "logger"
]
