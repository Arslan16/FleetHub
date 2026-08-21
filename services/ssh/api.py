import asyncio
import asyncssh
import posixpath
from datetime import datetime, timezone
from stat import S_ISDIR

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    HTTPException,
    Depends
)

from dependencies import get_ssh_manager
from schemas import FileEntry, FilesResponse, GetFiles
from ssh_manager import SSHManager
from utils import websocket_to_ssh, ssh_to_websocket


api_rt: APIRouter = APIRouter(prefix="/api")
files_rt: APIRouter = APIRouter(prefix="/files")


api_rt.include_router(files_rt)


@api_rt.websocket("/connect")
async def connect_websocket(
    websocket: WebSocket,
    ssh_manager: SSHManager = Depends(get_ssh_manager)
):
    await websocket.accept()

    try:
        config = await websocket.receive_json()
        ssh_session = await ssh_manager.connect(
            host=config["host"],
            port=config.get("port", 22),
            username=config["username"],
            password=config["password"],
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
        try:
            await websocket.send_json({
                "type": "error",
                "data": str(error),
            })
        except Exception:
            pass

    except Exception as error:
        try:
            await websocket.send_json({
                "type": "error",
                "data": str(error),
            })
        except Exception:
            pass


@files_rt.post("/", response_model=FilesResponse)
async def get_files(
    data: GetFiles,
    ssh_manager: SSHManager = Depends(get_ssh_manager),
):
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
            if file.filename == ".":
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
                        tz=timezone.utc,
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

    except (OSError, asyncssh.Error) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )
