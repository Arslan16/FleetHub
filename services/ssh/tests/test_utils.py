"""
Тесты utils.py сервиса ssh.

Чистые функции (is_symbolic_link, content_disposition и т.п.) и
взаимодействия по WebSocket мокаются согласно `unittest.mock`.
Операции с файлами/директориями (SFTP) выполняются через реальное
подключение к тестовому контейнеру, поднятому Makefile'ом, - так тесты
проверяют настоящее поведение asyncssh, а не поведение мока.
"""
import os
import posixpath
import stat
import zipfile

from unittest.mock import AsyncMock, MagicMock

import asyncssh
import pytest

from fastapi import WebSocketDisconnect
from fastapi.responses import FileResponse, StreamingResponse

import utils
from schemas import DownloadFileRequest
from utils import (
    add_directory_to_zip,
    add_file_to_zip,
    content_disposition,
    create_directory_download,
    create_directory_zip,
    create_file_download,
    create_temp_zip,
    delete_remote_entry,
    download_file,
    is_directory,
    is_symbolic_link,
    rename_remote_entry,
    ssh_to_websocket,
    stream_remote_file,
    upload_file,
    wait_for_engine_connect,
    websocket_to_ssh,
)


# ----------------------------------------------------------------------- #
# wait_for_engine_connect
# ----------------------------------------------------------------------- #

class _SuccessfulConnectionCM:
    async def __aenter__(self):
        conn = MagicMock()
        conn.execute = AsyncMock()
        return conn

    async def __aexit__(self, *exc_info):
        return False


class _SuccessfulEngine:
    def connect(self):
        return _SuccessfulConnectionCM()


class _FailingConnectionCM:
    async def __aenter__(self):
        raise OSError("database is not reachable")

    async def __aexit__(self, *exc_info):
        return False


class _FailingEngine:
    def connect(self):
        return _FailingConnectionCM()


@pytest.mark.asyncio
async def test_wait_for_engine_connect_success():
    await wait_for_engine_connect(_SuccessfulEngine(), timeout=1)


@pytest.mark.asyncio
async def test_wait_for_engine_connect_timeout():
    with pytest.raises(TimeoutError):
        await wait_for_engine_connect(_FailingEngine(), timeout=0)


# ----------------------------------------------------------------------- #
# websocket_to_ssh / ssh_to_websocket
# ----------------------------------------------------------------------- #

class _FakeIncomingWebSocket:
    def __init__(self, messages):
        self._messages = list(messages)

    async def receive_json(self):
        if not self._messages:
            raise WebSocketDisconnect()
        return self._messages.pop(0)


@pytest.mark.asyncio
async def test_websocket_to_ssh_writes_input_and_resizes_terminal():
    process = MagicMock()
    process.stdin = MagicMock()
    process.change_terminal_size = MagicMock()

    websocket = _FakeIncomingWebSocket([
        {"type": "input", "data": "ls -la\n"},
        {"type": "resize", "cols": 120, "rows": 40},
    ])

    with pytest.raises(WebSocketDisconnect):
        await websocket_to_ssh(websocket, process)

    process.stdin.write.assert_called_once_with("ls -la\n")
    process.change_terminal_size.assert_called_once_with(120, 40)


@pytest.mark.asyncio
async def test_ssh_to_websocket_streams_output_until_empty_chunk():
    chunks = ["hello", "world", ""]

    class _FakeStdout:
        async def read(self, _size):
            return chunks.pop(0)

    process = MagicMock()
    process.stdout = _FakeStdout()

    websocket = MagicMock()
    websocket.send_json = AsyncMock()

    await ssh_to_websocket(websocket, process)

    assert websocket.send_json.await_count == 2
    websocket.send_json.assert_any_await({"type": "output", "data": "hello"})
    websocket.send_json.assert_any_await({"type": "output", "data": "world"})


# ----------------------------------------------------------------------- #
# is_symbolic_link / is_directory
# ----------------------------------------------------------------------- #

def test_is_symbolic_link_true_for_symlink():
    attrs = asyncssh.SFTPAttrs(permissions=stat.S_IFLNK | 0o777)
    assert is_symbolic_link(attrs) is True


def test_is_symbolic_link_false_without_permissions():
    attrs = asyncssh.SFTPAttrs(permissions=None)
    assert is_symbolic_link(attrs) is False


def test_is_directory_true_for_directory():
    attrs = asyncssh.SFTPAttrs(permissions=stat.S_IFDIR | 0o755)
    assert is_directory(attrs) is True


def test_is_directory_false_for_regular_file():
    attrs = asyncssh.SFTPAttrs(permissions=stat.S_IFREG | 0o644)
    assert is_directory(attrs) is False


# ----------------------------------------------------------------------- #
# content_disposition
# ----------------------------------------------------------------------- #

def test_content_disposition_ascii_filename():
    header = content_disposition("report.txt")
    assert 'filename="report.txt"' in header
    assert "filename*=UTF-8''report.txt" in header


def test_content_disposition_keeps_ascii_part_of_mixed_filename():
    header = content_disposition("отчёт.txt")
    assert 'filename=".txt"' in header
    assert "filename*=UTF-8''" in header


def test_content_disposition_falls_back_to_file_for_fully_non_ascii_name():
    header = content_disposition("профиль")
    assert 'filename="file"' in header


# ----------------------------------------------------------------------- #
# stream_remote_file / create_file_download
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_stream_remote_file_returns_full_content(session, raw_connection, remote_dir):
    path = f"{remote_dir}/data.bin"
    payload = b"x" * 5000
    await raw_connection.run(f"head -c 5000 /dev/zero | tr '\\0' 'x' > {path}", check=True)

    chunks = [chunk async for chunk in stream_remote_file(session, path, chunk_size=2048)]

    assert b"".join(chunks) == payload


@pytest.mark.asyncio
async def test_create_file_download_response_headers(session, raw_connection, remote_dir):
    path = f"{remote_dir}/note.txt"
    await raw_connection.run(f"printf 'hi' > {path}", check=True)

    response = await create_file_download(session=session, path=path)

    assert isinstance(response, StreamingResponse)
    assert response.media_type == "application/octet-stream"
    assert "note.txt" in response.headers["content-disposition"]


# ----------------------------------------------------------------------- #
# add_file_to_zip / add_directory_to_zip / create_temp_zip / create_directory_zip
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_add_file_to_zip_copies_remote_content(session, raw_connection, remote_dir, tmp_path):
    remote_path = f"{remote_dir}/inner.txt"
    await raw_connection.run(f"printf 'zip-me' > {remote_path}", check=True)

    sftp = await session.get_sftp()
    archive_path = tmp_path / "out.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        await add_file_to_zip(
            sftp=sftp,
            archive=archive,
            remote_path=remote_path,
            archive_path="inner.txt",
        )

    with zipfile.ZipFile(archive_path) as archive:
        assert archive.read("inner.txt") == b"zip-me"


@pytest.mark.asyncio
async def test_add_directory_to_zip_recurses_and_skips_symlinks(session, raw_connection, remote_dir, tmp_path):
    await raw_connection.run(
        f"mkdir -p {remote_dir}/sub "
        f"&& printf 'root' > {remote_dir}/root.txt "
        f"&& printf 'nested' > {remote_dir}/sub/nested.txt "
        f"&& ln -s root.txt {remote_dir}/link.txt",
        check=True,
    )

    sftp = await session.get_sftp()
    archive_path = tmp_path / "dir.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        await add_directory_to_zip(
            sftp=sftp,
            archive=archive,
            remote_path=remote_dir,
            archive_path="download",
        )

    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()

    assert "download/root.txt" in names
    assert "download/sub/nested.txt" in names
    assert "download/link.txt" not in names


@pytest.mark.asyncio
async def test_add_directory_to_zip_broken_entry_raises_attribute_error(
    session,
    raw_connection,
    remote_dir,
    tmp_path,
    monkeypatch,
):
    """
    По докстрингу `add_directory_to_zip` должна пропускать битую запись,
    логировать предупреждение и продолжать упаковку остальных файлов.
    Но `CustomLogger` (logger.py) не реализует метод `.warning()` (есть
    только info/error/exception), поэтому при ошибке чтения одной записи
    фактически падает `AttributeError`, и упаковка прерывается целиком.
    Тест фиксирует ТЕКУЩЕЕ поведение кода (см. отчёт в сопроводительном
    сообщении).
    """
    await raw_connection.run(f"printf 'a' > {remote_dir}/a.txt", check=True)

    sftp = await session.get_sftp()

    async def failing_add_file(*args, **kwargs):
        raise OSError("boom")

    monkeypatch.setattr(utils, "add_file_to_zip", failing_add_file)

    with pytest.raises(AttributeError):
        with zipfile.ZipFile(tmp_path / "broken.zip", "w") as archive:
            await utils.add_directory_to_zip(
                sftp=sftp,
                archive=archive,
                remote_path=remote_dir,
                archive_path="download",
            )


def test_create_temp_zip_creates_empty_file():
    path = create_temp_zip()
    try:
        assert path.endswith(".zip")
        assert os.path.exists(path)
        assert os.path.getsize(path) == 0
    finally:
        os.unlink(path)


@pytest.mark.asyncio
async def test_create_directory_zip_builds_archive(session, raw_connection, remote_dir, tmp_path):
    await raw_connection.run(f"printf 'content' > {remote_dir}/file.txt", check=True)

    sftp = await session.get_sftp()
    local_path = str(tmp_path / "archive.zip")

    await create_directory_zip(sftp=sftp, remote_path=remote_dir, local_path=local_path)

    with zipfile.ZipFile(local_path) as archive:
        base = posixpath.basename(remote_dir)
        assert f"{base}/file.txt" in archive.namelist()


# ----------------------------------------------------------------------- #
# create_directory_download
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_create_directory_download_success_and_cleanup(session, raw_connection, remote_dir):
    await raw_connection.run(f"printf 'x' > {remote_dir}/f.txt", check=True)
    sftp = await session.get_sftp()

    response = await create_directory_download(session=session, sftp=sftp, path=remote_dir)

    assert isinstance(response, FileResponse)
    assert response.media_type == "application/zip"
    assert os.path.exists(response.path)

    await response.background()

    assert not os.path.exists(response.path)


@pytest.mark.asyncio
async def test_create_directory_download_error_invalidates_sftp(session, monkeypatch):
    sftp = await session.get_sftp()

    async def failing_scandir(*args, **kwargs):
        raise OSError("boom")
        yield  # pragma: no cover - делает функцию генератором

    monkeypatch.setattr(sftp, "scandir", failing_scandir)

    with pytest.raises(OSError):
        await create_directory_download(session=session, sftp=sftp, path="/root")

    assert session.sftp is None


# ----------------------------------------------------------------------- #
# download_file
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_download_file_dispatches_to_streaming_response_for_file(session, raw_connection, remote_dir):
    path = f"{remote_dir}/plain.txt"
    await raw_connection.run(f"printf 'plain' > {path}", check=True)

    response = await download_file(
        data=DownloadFileRequest(session_id=session.id, path=path),
        session=session,
    )

    assert isinstance(response, StreamingResponse)


@pytest.mark.asyncio
async def test_download_file_dispatches_to_file_response_for_directory(session, raw_connection, remote_dir):
    await raw_connection.run(f"printf 'x' > {remote_dir}/x.txt", check=True)

    response = await download_file(
        data=DownloadFileRequest(session_id=session.id, path=remote_dir),
        session=session,
    )

    assert isinstance(response, FileResponse)


@pytest.mark.asyncio
async def test_download_file_missing_path_invalidates_sftp(session):
    data = DownloadFileRequest(session_id=session.id, path="/no/such/path")

    with pytest.raises((OSError, asyncssh.Error)):
        await download_file(data=data, session=session)

    assert session.sftp is None


# ----------------------------------------------------------------------- #
# delete_remote_entry
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_delete_remote_entry_removes_file(session, raw_connection, remote_dir):
    path = f"{remote_dir}/todelete.txt"
    await raw_connection.run(f"printf 'x' > {path}", check=True)
    sftp = await session.get_sftp()

    await delete_remote_entry(sftp=sftp, path=path)

    result = await raw_connection.run(f"test -e {path}", check=False)
    assert result.exit_status != 0


@pytest.mark.asyncio
async def test_delete_remote_entry_removes_symlink_without_following_it(session, raw_connection, remote_dir):
    target = f"{remote_dir}/target.txt"
    link = f"{remote_dir}/link.txt"
    await raw_connection.run(f"printf 'x' > {target} && ln -s target.txt {link}", check=True)
    sftp = await session.get_sftp()

    await delete_remote_entry(sftp=sftp, path=link)

    link_gone = await raw_connection.run(f"test -e {link}", check=False)
    target_still_there = await raw_connection.run(f"test -e {target}", check=False)
    assert link_gone.exit_status != 0
    assert target_still_there.exit_status == 0


@pytest.mark.asyncio
async def test_delete_remote_entry_removes_directory_recursively(session, raw_connection, remote_dir):
    await raw_connection.run(
        f"mkdir -p {remote_dir}/nested/inner && printf 'x' > {remote_dir}/nested/inner/f.txt",
        check=True,
    )
    sftp = await session.get_sftp()

    await delete_remote_entry(sftp=sftp, path=f"{remote_dir}/nested")

    result = await raw_connection.run(f"test -e {remote_dir}/nested", check=False)
    assert result.exit_status != 0


# ----------------------------------------------------------------------- #
# upload_file
# ----------------------------------------------------------------------- #

class _FakeUploadFile:
    """Минимальная замена fastapi.UploadFile для юнит-теста upload_file."""

    def __init__(self, filename: str, content: bytes, chunk_size: int = 1024 * 1024):
        self.filename = filename
        self._chunks = [
            content[i:i + chunk_size]
            for i in range(0, len(content), chunk_size)
        ] or [b""]

    async def read(self, _size: int = -1) -> bytes:
        if not self._chunks:
            return b""
        return self._chunks.pop(0)


@pytest.mark.asyncio
async def test_upload_file_writes_remote_content(session, raw_connection, remote_dir):
    sftp = await session.get_sftp()
    upload = _FakeUploadFile("payload.txt", b"payload-body")

    result_path = await upload_file(sftp=sftp, file=upload, remote_path=remote_dir)

    assert result_path == f"{remote_dir}/payload.txt"

    result = await raw_connection.run(f"cat {result_path}", check=True)
    assert result.stdout == "payload-body"


@pytest.mark.asyncio
async def test_upload_file_empty_filename_raises_value_error(session):
    sftp = await session.get_sftp()
    upload = _FakeUploadFile("", b"data")

    with pytest.raises(ValueError):
        await upload_file(sftp=sftp, file=upload, remote_path="/tmp")


# ----------------------------------------------------------------------- #
# rename_remote_entry
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_rename_remote_entry_renames_file(session, raw_connection, remote_dir):
    old_path = f"{remote_dir}/old.txt"
    await raw_connection.run(f"printf 'x' > {old_path}", check=True)
    sftp = await session.get_sftp()

    new_path = await rename_remote_entry(sftp=sftp, path=old_path, name="new.txt")

    assert new_path == f"{remote_dir}/new.txt"

    old_exists = await raw_connection.run(f"test -e {old_path}", check=False)
    new_exists = await raw_connection.run(f"test -e {new_path}", check=False)
    assert old_exists.exit_status != 0
    assert new_exists.exit_status == 0
