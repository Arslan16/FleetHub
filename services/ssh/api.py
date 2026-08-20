import asyncio

import asyncssh

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from utils import websocket_to_ssh, ssh_to_websocket


api_rt = APIRouter(prefix="/api")


@api_rt.websocket("/connect")
async def connect_websocket(websocket: WebSocket):
    await websocket.accept()

    try:
        config = await websocket.receive_json()

        async with asyncssh.connect(
            config["host"],
            port=config.get("port", 22),
            username=config["username"],
            password=config["password"],
            known_hosts=None
        ) as connection:

            process = await connection.create_process(
                term_type="xterm",
                term_size=(80, 24),
            )

            await websocket.send_json({
                "type": "connected",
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
