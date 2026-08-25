import asyncio
import asyncssh
import contextlib
import posixpath
import httpx

from datetime import datetime, UTC

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    HTTPException,
    Depends,
    UploadFile,
    Form,
    File,
    status
)
from fastapi.responses import JSONResponse
from dependencies import get_ssh_manager, authenticate_user, get_ssh_credentials
from http_client import HTTP
from logger import logger
from schemas import (
    FileEntry,
    FilesResponse,
    GetFiles,
    DownloadFileRequest,
    DeleteFileRequest,
    CreateFileRequest,
    RenameFileRequest,
    SSHCredentials
)
from stat import S_ISDIR
from ssh_manager import SSHManager
from utils import (
    websocket_to_ssh,
    ssh_to_websocket,
    download_file,
    delete_remote_entry,
    upload_file,
    rename_remote_entry
)


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(authenticate_user)])
"""Основной роутер API SSH-сервиса."""


files_rt: APIRouter = APIRouter(prefix="/files")
"""Роутер для работы с файлами на удалённых серверах."""


api_rt.include_router(files_rt)


@api_rt.get("/public-key")
async def pub_key_get_handler(
    ssh_manager: SSHManager = Depends(get_ssh_manager)
):
    """
    Возвращает публичный ключ для шифрования авторизационных данных ssh

    Args:
        ssh_manager (SSHManager): Реестр активных SSH-сессий.

    Returns:
        JSONResponse: Json с полем `key` который содержит публичный ключ
    """
    return JSONResponse({"key": ssh_manager.PUBLIC_KEY})


@api_rt.websocket("/connect")
async def connect_websocket(
    websocket: WebSocket,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
    credintails: SSHCredentials = Depends(get_ssh_credentials)
):
    """Открывает интерактивную SSH-сессию (терминал) через WebSocket.

    Принимает от клиента параметры подключения, устанавливает SSH-сессию,
    запускает удалённый шелл и затем прозрачно пересылает данные между
    WebSocket-соединением и процессом в обе стороны до разрыва связи.

    Args:
        websocket (WebSocket): WebSocket-соединение с клиентом.
        ssh_manager (SSHManager): Реестр активных SSH-сессий.
    """
    try:
        response: httpx.Response = await HTTP.check_server_ownership(credintails.id, websocket.cookies)
        if not response.status_code == status.HTTP_200_OK:
            await websocket.send_json({
                "type": "closed"
            })
            await websocket.close()
            return

        ssh_session = await ssh_manager.connect(
            host=credintails.host,
            port=credintails.port,
            username=credintails.username,
            password=credintails.password,
        )
        process = await ssh_session.connection.create_process(
            term_type="xterm",
            term_size=(80, 24),
        )

        await websocket.send_json({
            "type": "connected",
            "session_id": ssh_session.id,
        })

        await asyncio.gather(
            ssh_to_websocket(websocket, process),
            websocket_to_ssh(websocket, process),
        )

    except WebSocketDisconnect:
        pass

    except asyncssh.Error as error:
        with contextlib.suppress(Exception):
            await websocket.send_json({
                "type": "error",
                "data": str(error),
            })

    except Exception as error:
        with contextlib.suppress(Exception):
            await websocket.send_json({
                "type": "error",
                "data": str(error),
            })


@files_rt.post("/", response_model=FilesResponse)
async def get_files(
    data: GetFiles,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """Возвращает список файлов и директорий по указанному пути.

    Args:
        data (GetFiles): Идентификатор SSH-сессии и путь для просмотра.
        ssh_manager (SSHManager): Реестр активных SSH-сессий.

    Returns:
        FilesResponse: Путь и отсортированный список записей в нём
        (сначала директории, затем файлы, каждая группа — по алфавиту).

    Raises:
        HTTPException: 401, если сессия не найдена; 400, если сервер
            вернул ошибку при чтении директории.
    """
    session = ssh_manager.get(data.session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    try:
        sftp = await session.get_sftp()

        entries: list[FileEntry] = []

        for file in await sftp.readdir(data.path):
            if file.filename in ("."):
                continue

            entry_path = posixpath.join(
                data.path,
                file.filename,
            )

            entries.append(
                FileEntry(
                    name=file.filename,
                    path=entry_path,
                    size=file.attrs.size or 0,
                    modifiedAt=datetime.fromtimestamp(
                        file.attrs.mtime or 0,
                        tz=UTC,
                    ),
                    isDirectory=S_ISDIR(file.attrs.permissions),
                )
            )

        entries.sort(
            key=lambda entry: (
                not entry.isDirectory,
                entry.name.lower(),
            )
        )

        return FilesResponse(
            path=data.path,
            entries=entries,
        )

    except (OSError, asyncssh.Error) as exc:
        await session.invalidate_sftp()
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@files_rt.post("/download")
async def download_file_endpoint(
    data: DownloadFileRequest,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """Скачивает файл или директорию (в виде zip) с удалённого сервера.

    Args:
        data (DownloadFileRequest): Идентификатор SSH-сессии и путь к
            файлу или директории.
        ssh_manager (SSHManager): Реестр активных SSH-сессий.

    Returns:
        FileResponse | StreamingResponse: Содержимое файла или архив
        директории как вложение для скачивания.

    Raises:
        HTTPException: 401, если сессия не найдена; 400, если сервер
            вернул ошибку при чтении файла/директории.
    """
    session = ssh_manager.get(data.session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    try:
        return await download_file(
            data=data,
            session=session,
        )

    except (OSError, asyncssh.Error) as exc:
        logger.exception(exc)
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@files_rt.post("/delete")
async def delete_file_endpoint(
    data: DeleteFileRequest,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """Удаляет файл, симлинк или директорию по SFTP.

    Директории удаляются рекурсивно вместе со всем содержимым.

    Args:
        data (DeleteFileRequest): Идентификатор SSH-сессии и путь.
        ssh_manager (SSHManager): Реестр активных SSH-сессий.

    Raises:
        HTTPException: 401, если сессия не найдена; 400, если удаление
            завершилось ошибкой на удалённом сервере.
    """
    session = ssh_manager.get(data.session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    path = posixpath.normpath(data.path)

    try:
        sftp = await session.get_sftp()

        await delete_remote_entry(
            sftp=sftp,
            path=path,
        )

    except (OSError, asyncssh.Error) as exc:
        logger.exception(exc)

        await session.invalidate_sftp()

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return JSONResponse({
        "path": path,
        "deleted": True,
    })


@files_rt.post("/upload")
async def upload_file_endpoint(
    session_id: str = Form(...),
    path: str = Form("/"),
    file: UploadFile = File(...),
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """Загружает файл на удалённый сервер по SFTP.

    Args:
        session_id (str): Идентификатор SSH-сессии.
        path (str): Директория назначения на удалённом сервере.
        file (UploadFile): Загружаемый файл.
        ssh_manager (SSHManager): Реестр активных SSH-сессий.

    Returns:
        JSONResponse: Путь к загруженному файлу и статус операции.

    Raises:
        HTTPException: 401, если сессия не найдена; 400, если загрузка
            завершилась ошибкой.
    """
    session = ssh_manager.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    remote_path = posixpath.normpath(path)

    try:
        sftp = await session.get_sftp()

        attrs = await sftp.stat(remote_path)

        if not S_ISDIR(attrs.permissions):
            raise HTTPException(
                status_code=400,
                detail="Destination path is not a directory",
            )

        uploaded_path = await upload_file(
            sftp=sftp,
            file=file,
            remote_path=remote_path,
        )

    except (OSError, asyncssh.Error) as exc:
        logger.exception(exc)

        await session.invalidate_sftp()

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()

    return JSONResponse({
        "path": uploaded_path,
        "uploaded": True,
    })


@files_rt.post("/create")
async def create_file_endpoint(
    data: CreateFileRequest,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """
    Создаёт файл или директорию на удалённом сервере.

    Args:
        data (CreateFileRequest): Данные для создания файла или директории.
        ssh_manager (SSHManager): Менеджер SSH-сессий.

    Returns:
        JSONResponse: Информация о созданном файле или директории.

    Raises:
        HTTPException:
            - 401: SSH-сессия не найдена.
            - 400: Не удалось создать файл или директорию.
    """

    session = ssh_manager.get(data.session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    path = posixpath.normpath(
        posixpath.join(data.path, data.name),
    )

    try:
        sftp = await session.get_sftp()

        if data.type == "Directory":
            await sftp.mkdir(path)
        else:
            async with sftp.open(path, "w"):
                pass
    except (OSError, asyncssh.Error) as exc:
        logger.exception(exc)

        await session.invalidate_sftp()

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return JSONResponse({
        "path": path,
        "type": data.type,
        "created": True,
    })


@files_rt.post("/rename")
async def rename_file_endpoint(
    data: RenameFileRequest,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
    """
    Переименовывает файл или директорию на удалённом сервере.

    Args:
        data (RenameFileRequest): Данные для переименования файла или директории.
        ssh_manager (SSHManager): Менеджер SSH-сессий.

    Returns:
        JSONResponse: Информация о переименованном файле или директории.

    Raises:
        HTTPException:
            - 401: SSH-сессия не найдена.
            - 400: Передано некорректное имя или операция переименования завершилась ошибкой.
    """

    session = ssh_manager.get(data.session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="SSH session not found",
        )

    path = posixpath.normpath(data.path)
    name = data.name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Name cannot be empty",
        )

    if name in (".", ".."):
        raise HTTPException(
            status_code=400,
            detail="Invalid name",
        )

    try:
        sftp = await session.get_sftp()

        renamed_path = await rename_remote_entry(
            sftp=sftp,
            path=path,
            name=name,
        )

    except (OSError, asyncssh.Error) as exc:
        logger.exception(exc)

        await session.invalidate_sftp()

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return JSONResponse({
        "path": renamed_path,
        "renamed": True,
    })


__all__: list[str] = [
    "api_rt"
]
