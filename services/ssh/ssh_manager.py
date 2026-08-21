import uuid
from dataclasses import dataclass
from typing import Optional

import asyncssh


@dataclass
class SSHSession:
    id: str
    connection: asyncssh.SSHClientConnection
    sftp: Optional[asyncssh.SFTPClient] = None

    async def get_sftp(self) -> asyncssh.SFTPClient:
        if self.sftp is None:
            self.sftp = await self.connection.start_sftp_client()

        return self.sftp

    async def close(self) -> None:
        if self.sftp is not None:
            self.sftp.exit()
            self.sftp = None

        self.connection.close()

        try:
            await self.connection.wait_closed()
        except (asyncssh.Error, OSError):
            pass


class SSHManager:
    def __init__(self) -> None:
        self._sessions: dict[str, SSHSession] = {}

    async def connect(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
    ) -> SSHSession:

        connection = await asyncssh.connect(
            host,
            port=port,
            username=username,
            password=password,
            known_hosts=None,
        )
        session_id = self.gen_session_id()
        session = SSHSession(
            id=session_id,
            connection=connection,
        )

        self._sessions[session_id] = session

        return session

    def get(self, session_id: str) -> SSHSession | None:
        return self._sessions.get(session_id)

    async def close(self, session_id: str) -> None:
        session = self._sessions.pop(session_id, None)

        if session is not None:
            await session.close()

    async def close_all(self) -> None:
        sessions = list(self._sessions.items())

        self._sessions.clear()

        for _, session in sessions:
            await session.close()

    def gen_session_id(self) -> str:
        session_id = uuid.uuid4().hex
        while session_id in self._sessions:
            session_id = uuid.uuid4().hex
        return session_id


__all__: list[str] = [
    "SSHSession",
    "SSHManager"
]