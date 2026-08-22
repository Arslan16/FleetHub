"""
Модуль вспомогательных функций сервиса ssh.

Содержит утилиты для проксирования терминала через WebSocket, а также для
просмотра и скачивания файлов/директорий с удалённого сервера по SFTP.
"""

import asyncio
import asyncpg
import asyncssh
import contextlib
import posixpath
import os
import tempfile
import zipfile

from collections.abc import AsyncIterator
from urllib.parse import quote

from fastapi import WebSocket, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from starlette.background import BackgroundTask
from stat import S_ISDIR, S_ISLNK
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine

from logger import logger
from schemas import DownloadFileRequest
from ssh_manager import SSHSession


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


async def websocket_to_ssh(
    websocket: WebSocket,
    process: asyncssh.SSHClientProcess,
) -> None:
    """Пересылает ввод пользователя из WebSocket в SSH-процесс.

    Читает сообщения из WebSocket в бесконечном цикле и в зависимости от
    типа сообщения либо пишет данные в stdin удалённого процесса (ввод
    с клавиатуры), либо меняет размер псевдотерминала (при ресайзе окна
    браузера).

    Args:
        websocket (WebSocket): Открытое соединение с клиентом.
        process (asyncssh.SSHClientProcess): Интерактивный процесс,
            запущенный на удалённом сервере (шелл).

    Raises:
        WebSocketDisconnect: Если клиент закрыл соединение.
    """
    while True:
        message = await websocket.receive_json()

        if message["type"] == "input":
            process.stdin.write(message["data"])

        elif message["type"] == "resize":
            process.change_terminal_size(
                message["cols"],
                message["rows"],
            )


async def ssh_to_websocket(
    websocket: WebSocket,
    process: asyncssh.SSHClientProcess,
) -> None:
    """Пересылает вывод SSH-процесса в WebSocket клиента.

    Читает данные из stdout удалённого процесса блоками и отправляет их
    клиенту как сообщения типа "output". Завершается, когда удалённый
    процесс закрывает stdout (сессия завершена).

    Args:
        websocket (WebSocket): Открытое соединение с клиентом.
        process (asyncssh.SSHClientProcess): Интерактивный процесс,
            запущенный на удалённом сервере (шелл).
    """
    while True:
        data = await process.stdout.read(4096)

        if not data:
            break

        await websocket.send_json({
            "type": "output",
            "data": data,
        })


def is_symbolic_link(attrs: asyncssh.SFTPAttrs) -> bool:
    """Проверяет, является ли запись символической ссылкой.

    Args:
        attrs (asyncssh.SFTPAttrs): Атрибуты файловой записи, полученные
            от SFTP-сервера.

    Returns:
        bool: True, если запись — символическая ссылка.
    """
    return (
        attrs.permissions is not None
        and S_ISLNK(attrs.permissions)
    )


def is_directory(attrs: asyncssh.SFTPAttrs) -> bool:
    """Проверяет, является ли запись директорией.

    Args:
        attrs (asyncssh.SFTPAttrs): Атрибуты файловой записи, полученные
            от SFTP-сервера.

    Returns:
        bool: True, если запись — директория.
    """
    return (
        attrs.permissions is not None
        and S_ISDIR(attrs.permissions)
    )


def content_disposition(filename: str) -> str:
    """Формирует корректное значение заголовка Content-Disposition.

    Имена файлов на удалённом сервере могут содержать не-ASCII символы
    (например, кириллицу), которые нельзя напрямую поместить в HTTP-заголовок.
    Функция отдаёт совместимый ASCII-fallback в параметре `filename` и
    полное имя в кодировке UTF-8 в параметре `filename*` согласно RFC 5987 —
    так браузер покажет корректное имя файла, а сервер не упадёт на попытке
    закодировать заголовок.

    Args:
        filename (str): Исходное (возможно не-ASCII) имя файла.

    Returns:
        str: Готовое значение заголовка Content-Disposition.
    """
    ascii_fallback = filename.encode("ascii", "ignore").decode("ascii") or "file"
    encoded = quote(filename, safe="")

    return (
        f'attachment; filename="{ascii_fallback}"; '
        f"filename*=UTF-8''{encoded}"
    )


async def stream_remote_file(
    session: SSHSession,
    path: str,
    chunk_size: int = 1024 * 1024,
) -> AsyncIterator[bytes]:
    """Стримит содержимое удалённого файла по частям.

    Открывает файл через SFTP-клиент сессии и последовательно отдаёт его
    содержимое блоками. Если во время чтения происходит протокольная
    ошибка SFTP (например, `SFTPBadMessage` из-за рассинхронизации канала),
    закэшированный SFTP-клиент сессии инвалидируется, чтобы последующие
    запросы не использовали сломанный канал повторно, после чего ошибка
    пробрасывается дальше.

    Args:
        session (SSHSession): SSH-сессия пользователя.
        path (str): Абсолютный путь к файлу на удалённом сервере.
        chunk_size (int): Размер блока чтения в байтах.

    Yields:
        bytes: Очередной блок содержимого файла.

    Raises:
        asyncssh.Error: При ошибке чтения файла по SFTP.
        OSError: При сетевой ошибке во время чтения.
    """
    sftp = await session.get_sftp()

    try:
        async with sftp.open(path, "rb") as file:
            while True:
                chunk = await file.read(chunk_size)

                if not chunk:
                    break

                yield chunk

    except (asyncssh.Error, OSError):
        await session.invalidate_sftp()
        raise


async def create_file_download(
    session: SSHSession,
    path: str,
) -> StreamingResponse:
    """Готовит потоковый ответ для скачивания одного файла.

    Args:
        session (SSHSession): SSH-сессия пользователя.
        path (str): Абсолютный путь к файлу на удалённом сервере.

    Returns:
        StreamingResponse: Ответ FastAPI, стримящий содержимое файла
        клиенту как вложение (`Content-Disposition: attachment`).
    """
    filename = posixpath.basename(path)

    return StreamingResponse(
        stream_remote_file(session=session, path=path),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": content_disposition(filename),
        },
    )


async def add_file_to_zip(
    sftp: asyncssh.SFTPClient,
    archive: zipfile.ZipFile,
    remote_path: str,
    archive_path: str,
    chunk_size: int = 1024 * 1024,
) -> None:
    """Копирует один удалённый файл внутрь открытого zip-архива.

    Args:
        sftp (asyncssh.SFTPClient): Активный SFTP-клиент.
        archive (zipfile.ZipFile): Открытый на запись zip-архив.
        remote_path (str): Путь к файлу на удалённом сервере.
        archive_path (str): Путь, под которым файл будет сохранён внутри
            архива.
        chunk_size (int): Размер блока чтения в байтах.

    Raises:
        asyncssh.Error: При ошибке чтения файла по SFTP.
        OSError: При ошибке записи во временный архив.
    """
    async with sftp.open(remote_path, "rb") as source:
        with archive.open(archive_path, "w") as destination:
            while True:
                chunk = await source.read(chunk_size)

                if not chunk:
                    break

                destination.write(chunk)


async def add_directory_to_zip(
    sftp: asyncssh.SFTPClient,
    archive: zipfile.ZipFile,
    remote_path: str,
    archive_path: str,
) -> None:
    """Рекурсивно копирует содержимое удалённой директории в zip-архив.

    Симлинки пропускаются, чтобы не зациклиться и не выйти за пределы
    скачиваемой директории. Если отдельный файл или поддиректория не
    читается (например, из-за прав доступа), эта запись пропускается
    с предупреждением в лог, а упаковка остальных файлов продолжается —
    так единичная "битая" запись не обрывает скачивание всей директории.

    Args:
        sftp (asyncssh.SFTPClient): Активный SFTP-клиент.
        archive (zipfile.ZipFile): Открытый на запись zip-архив.
        remote_path (str): Путь к директории на удалённом сервере.
        archive_path (str): Путь, под которым директория будет сохранена
            внутри архива.
    """
    async for entry in sftp.scandir(remote_path):
        if entry.filename in (".", ".."):
            continue

        remote_entry = posixpath.join(remote_path, entry.filename)
        archive_entry = posixpath.join(archive_path, entry.filename)

        try:
            if is_symbolic_link(entry.attrs):
                continue

            if is_directory(entry.attrs):
                await add_directory_to_zip(
                    sftp=sftp,
                    archive=archive,
                    remote_path=remote_entry,
                    archive_path=archive_entry,
                )
            else:
                await add_file_to_zip(
                    sftp=sftp,
                    archive=archive,
                    remote_path=remote_entry,
                    archive_path=archive_entry,
                )
        except (asyncssh.Error, OSError) as error:
            logger.warning(
                "Пропущена запись при упаковке '%s': %s",
                remote_entry,
                error,
            )


def create_temp_zip() -> str:
    """Создаёт временный файл для будущего zip-архива.

    Returns:
        str: Путь к пустому временному файлу с расширением .zip.
    """
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as file:
        return file.name


async def create_directory_zip(
    sftp: asyncssh.SFTPClient,
    remote_path: str,
    local_path: str,
) -> None:
    """Собирает zip-архив с рекурсивным содержимым удалённой директории.

    Args:
        sftp (asyncssh.SFTPClient): Активный SFTP-клиент.
        remote_path (str): Путь к директории на удалённом сервере.
        local_path (str): Путь к локальному временному файлу, в который
            будет записан архив.

    Raises:
        asyncssh.Error: При ошибке чтения директории по SFTP.
        OSError: При ошибке записи локального архива.
    """
    archive_name = posixpath.basename(remote_path) or "download"

    with zipfile.ZipFile(
        local_path,
        "w",
        compression=zipfile.ZIP_DEFLATED,
    ) as archive:
        await add_directory_to_zip(
            sftp=sftp,
            archive=archive,
            remote_path=remote_path,
            archive_path=archive_name,
        )


async def create_directory_download(
    session: SSHSession,
    sftp: asyncssh.SFTPClient,
    path: str,
) -> FileResponse:
    """Готовит ответ для скачивания директории в виде zip-архива.

    Собирает архив во временный файл на диске сервиса, после чего отдаёт
    его клиенту. Временный файл удаляется в фоновой задаче после того,
    как ответ будет полностью отправлен. Если сборка архива завершилась
    ошибкой, временный файл удаляется сразу, а SFTP-клиент сессии
    инвалидируется, чтобы не переиспользовать потенциально сломанный канал.

    Args:
        session (SSHSession): SSH-сессия пользователя (для инвалидации
            SFTP-клиента при ошибке).
        sftp (asyncssh.SFTPClient): Активный SFTP-клиент этой сессии.
        path (str): Путь к директории на удалённом сервере.

    Returns:
        FileResponse: Ответ FastAPI с готовым zip-архивом как вложением.

    Raises:
        asyncssh.Error: При ошибке чтения директории по SFTP.
        OSError: При ошибке записи локального архива.
    """
    temporary_path = create_temp_zip()

    try:
        await create_directory_zip(
            sftp=sftp,
            remote_path=path,
            local_path=temporary_path,
        )
    except (asyncssh.Error, OSError):
        with contextlib.suppress(OSError):
            os.unlink(temporary_path)

        await session.invalidate_sftp()
        raise

    filename = f"{posixpath.basename(path) or 'download'}.zip"

    return FileResponse(
        temporary_path,
        media_type="application/zip",
        headers={
            "Content-Disposition": content_disposition(filename),
        },
        background=BackgroundTask(os.unlink, temporary_path),
    )


async def download_file(
    data: DownloadFileRequest,
    session: SSHSession,
) -> FileResponse | StreamingResponse:
    """Готовит ответ для скачивания файла или директории по SFTP.

    Определяет, что находится по указанному пути — файл или директория —
    и в зависимости от этого возвращает либо потоковую отдачу файла, либо
    zip-архив с рекурсивным содержимым директории.

    Args:
        data (DownloadFileRequest): Параметры запроса (id сессии и путь).
        session (SSHSession): SSH-сессия пользователя.

    Returns:
        FileResponse | StreamingResponse: Готовый ответ FastAPI для отдачи
        клиенту.

    Raises:
        asyncssh.Error: Если путь не найден или произошла ошибка SFTP.
        OSError: При сетевой ошибке во время обращения к серверу.
    """
    path = posixpath.normpath(data.path)

    try:
        sftp = await session.get_sftp()
        attrs = await sftp.stat(path)
    except (asyncssh.Error, OSError):
        await session.invalidate_sftp()
        raise

    if is_directory(attrs):
        return await create_directory_download(
            session=session,
            sftp=sftp,
            path=path,
        )

    return await create_file_download(
        session=session,
        path=path,
    )


async def delete_remote_entry(
    sftp: asyncssh.SFTPClient,
    path: str,
) -> None:
    """Рекурсивно удаляет файл, симлинк или директорию.

    Директории удаляются вместе со всем содержимым.
    Симлинки удаляются как обычные записи и никогда не обходятся
    рекурсивно, чтобы не следовать по ним за пределы удаляемой директории.

    Args:
        sftp (asyncssh.SFTPClient): Активный SFTP-клиент.
        path (str): Путь к удаляемой записи.

    Raises:
        asyncssh.Error: При ошибке операции SFTP.
        OSError: При сетевой ошибке.
    """
    attrs = await sftp.lstat(path)

    if is_symbolic_link(attrs):
        await sftp.remove(path)
        return

    if not is_directory(attrs):
        await sftp.remove(path)
        return

    async for entry in sftp.scandir(path):
        if entry.filename in (".", ".."):
            continue

        entry_path = posixpath.join(
            path,
            entry.filename,
        )

        await delete_remote_entry(
            sftp=sftp,
            path=entry_path,
        )

    await sftp.rmdir(path)


async def upload_file(
    sftp: asyncssh.SFTPClient,
    file: UploadFile,
    remote_path: str,
) -> str:
    """
    Загружает файл на удалённый сервер через SFTP.

    Args:
        sftp (asyncssh.SFTPClient): SFTP-клиент для работы с удалённым сервером.
        file (UploadFile): Загружаемый файл.
        remote_path (str): Путь к директории на удалённом сервере.

    Returns:
        str: Полный путь к загруженному файлу на удалённом сервере.

    Raises:
        ValueError: Если имя загружаемого файла пустое.
    """
    filename = posixpath.basename(file.filename or "")

    if not filename:
        raise ValueError("Filename is empty")

    remote_file_path = posixpath.join(
        remote_path,
        filename,
    )

    async with sftp.open(
        remote_file_path,
        "wb",
    ) as remote_file:
        while True:
            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            await remote_file.write(chunk)

    return remote_file_path


async def rename_remote_entry(
    sftp: asyncssh.SFTPClient,
    path: str,
    name: str,
) -> str:
    """
    Переименовывает файл или директорию на удалённом сервере.

    Args:
        sftp (asyncssh.SFTPClient): SFTP-клиент для работы с удалённым сервером.
        path (str): Текущий путь к файлу или директории.
        name (str): Новое имя файла или директории.

    Returns:
        str: Новый путь к переименованному объекту.
    """
    destination = posixpath.join(
        posixpath.dirname(path),
        name,
    )

    await sftp.rename(
        path,
        destination,
    )

    return destination


__all__: list[str] = [
    "wait_for_engine_connect",
    "websocket_to_ssh",
    "ssh_to_websocket",
    "is_symbolic_link",
    "is_directory",
    "content_disposition",
    "stream_remote_file",
    "create_file_download",
    "create_directory_download",
    "download_file",
    "delete_remote_entry",
    "upload_file",
    "rename_remote_entry"
]
