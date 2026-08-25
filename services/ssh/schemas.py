"""
Модуль описания Pydantic-моделей для работы с файлами на удалённых серверах.

Доступные модели:
    - FileEntry: Информация о файле или директории.
    - FilesResponse: Список файлов и директорий в указанном пути.
    - GetFiles: Параметры получения содержимого директории.
    - DownloadFileRequest: Параметры загрузки файла.
    - DeleteFileRequest: Параметры удаления файла или директории.
    - CreateFileRequest: Параметры создания файла или директории.
    - RenameFileRequest: Параметры переименования файла или директории.
"""
from datetime import datetime
from enum import StrEnum

from typing import Literal

from pydantic import BaseModel


class UserContext(BaseModel):
    """
    Контекст авторизованного пользователя.

    Используется для передачи информации о пользователе между сервисами
    и проверки прав доступа при выполнении операций.
    """

    class UserRoles(StrEnum):
        """
        Возможные роли пользователей в системе.
        """

        client = "client"
        admin = "admin"

    id: int
    """Уникальный идентификатор пользователя."""

    role: str
    """Роль пользователя в системе."""


class FileEntry(BaseModel):
    """
    Информация о файле или директории на удалённом сервере.
    """

    name: str
    """Имя файла или директории."""

    path: str
    """Полный путь к файлу или директории."""

    size: int
    """Размер файла или директории в байтах."""

    modifiedAt: datetime
    """Дата и время последнего изменения."""

    isDirectory: bool
    """Определяет, является ли объект директорией."""


class FilesResponse(BaseModel):
    """
    Ответ с содержимым директории на удалённом сервере.
    """

    path: str
    """Путь к директории, содержимое которой было получено."""

    entries: list[FileEntry]
    """Список файлов и директорий в указанном пути."""


class GetFiles(BaseModel):
    """
    Параметры запроса содержимого директории на удалённом сервере.
    """

    session_id: str
    """Идентификатор SSH-сессии."""

    path: str
    """Путь к директории, содержимое которой необходимо получить."""


class DownloadFileRequest(BaseModel):
    """
    Параметры запроса загрузки файла с удалённого сервера.
    """

    session_id: str
    """Идентификатор SSH-сессии."""

    path: str
    """Путь к файлу на удалённом сервере."""


class DeleteFileRequest(BaseModel):
    """
    Параметры запроса удаления файла или директории на удалённом сервере.
    """

    session_id: str
    """Идентификатор SSH-сессии."""

    path: str
    """Путь к файлу или директории на удалённом сервере."""


class CreateFileRequest(BaseModel):
    """
    Параметры создания файла или директории на удалённом сервере.
    """

    session_id: str
    """Идентификатор SSH-сессии."""

    path: str
    """Путь к директории, в которой необходимо создать объект."""

    name: str
    """Имя создаваемого файла или директории."""

    type: Literal["Directory", "File"]
    """Тип создаваемого объекта."""


class RenameFileRequest(BaseModel):
    """
    Параметры переименования файла или директории на удалённом сервере.
    """

    session_id: str
    """Идентификатор SSH-сессии."""

    path: str
    """Путь к файлу или директории, которую необходимо переименовать."""

    name: str
    """Новое имя файла или директории."""


class SSHCredentials(BaseModel):
    """Учётные данные для подключения к удалённому SSH-серверу."""

    id: int
    """Идентификатор сервера."""

    host: str
    """Адрес удалённого SSH-сервера."""

    port: int = 22
    """Порт SSH-сервера."""

    username: str
    """Имя пользователя для аутентификации на SSH-сервере."""

    password: str
    """Пароль пользователя для аутентификации на SSH-сервере."""


__all__: list[str] = [
    "FileEntry",
    "FilesResponse",
    "GetFiles",
    "DownloadFileRequest",
    "DeleteFileRequest",
    "CreateFileRequest",
    "RenameFileRequest",
    "SSHCredentials"
]
