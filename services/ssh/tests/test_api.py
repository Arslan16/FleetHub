"""
Тесты api.py сервиса ssh.

Тесты используют реальное SSH/SFTP-подключение к тестовому контейнеру,
поднятому через `ssh/Makefile` (см. `conftest.py`). Зависимости FastAPI
подменяются на изолированный `SSHManager` через `app.dependency_overrides`,
как это сделано в тестах fleet/authorize.
"""
import io
import posixpath
import zipfile

import asyncssh
import pytest

from hypothesis import given, settings
from httpx import AsyncClient, Response
from starlette import status

from config import SSH_MANAGER
from dependencies import authenticate_user
from http_client import HTTP
from main import app
from schemas import UserContext


from .factories import my_hypothesis_settings, name_factory


async def fake_admin_user():
    return UserContext(id=1, role=UserContext.UserRoles.admin.value)


async def fake_check_server_ownership_success(*args, **kwargs):
    return Response(status.HTTP_200_OK)


async def fake_check_server_ownership_fail(*args, **kwargs):
    return Response(status.HTTP_403_FORBIDDEN)


app.dependency_overrides[authenticate_user] = fake_admin_user


@pytest.mark.asyncio
async def test_ssh_connection(ssh_connection_config):
    """Санити-проверка: тестовый контейнер действительно принимает SSH."""
    async with asyncssh.connect(
        **ssh_connection_config,
        known_hosts=None,
    ) as connection:
        result = await connection.run(
            "echo hello",
            check=True,
        )

    assert result.stdout.strip() == "hello"


def test_connect_websocket_not_server_owner(
    ws_client,
    ssh_connection_config,
    monkeypatch,
):
    monkeypatch.setattr(HTTP, "check_server_ownership", fake_check_server_ownership_fail)

    credentials = {
        "id": 1,
        **ssh_connection_config,
    }

    with ws_client.websocket_connect("/api/connect") as ws:
        ws.send_json({
            "credentials": SSH_MANAGER.encrypt_credentials(credentials),
        })

        message = ws.receive_json()

    assert message["type"] == "closed"


def test_connect_websocket_success(
    ws_client,
    ssh_connection_config,
    monkeypatch,
):
    monkeypatch.setattr(HTTP, "check_server_ownership", fake_check_server_ownership_success)

    credentials = {
        "id": 1,
        **ssh_connection_config,
    }

    with ws_client.websocket_connect("/api/connect") as ws:
        ws.send_json({
            "credentials": SSH_MANAGER.encrypt_credentials(credentials),
        })

        message = ws.receive_json()

    assert message["type"] == "connected"
    assert "session_id" in message


def test_connect_websocket_invalid_credentials(
    ws_client,
    ssh_connection_config,
    monkeypatch
):
    monkeypatch.setattr(HTTP, "check_server_ownership", fake_check_server_ownership_success)
    with ws_client.websocket_connect("/api/connect") as ws:
        ws.send_json({
            "credentials": SSH_MANAGER.encrypt_credentials(
                {
                    "id": 1,
                    **ssh_connection_config,
                    "password": "definitely-wrong-password"
                }
            )
        })
        message = ws.receive_json()
        assert message["type"] == "error"


def test_connect_websocket_malformed_config(
    ws_client,
    ssh_connection_config,
    monkeypatch
):
    """Пропущено обязательное поле config -> общий except Exception."""
    monkeypatch.setattr(HTTP, "check_server_ownership", fake_check_server_ownership_success)
    broken_config = {
        "credentials": {
            key: value
            for key, value in ssh_connection_config.items()
            if key != "username"
        }
    }
    broken_config["credentials"]["id"] = 1
    broken_config["credentials"] = SSH_MANAGER.encrypt_credentials(broken_config["credentials"])
    with pytest.raises(ValueError) as exc, ws_client.websocket_connect("/api/connect") as ws:
        ws.send_json(broken_config)

    assert "Invalid encrypted credentials" in str(exc.value)


# ----------------------------------------------------------------------- #
# POST /api/files/
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_get_files_success(client, session, raw_connection, remote_dir):
    await raw_connection.run(
        f"touch {remote_dir}/afile.txt {remote_dir}/Bfile.txt "
        f"&& mkdir -p {remote_dir}/adir {remote_dir}/Zdir",
        check=True,
    )

    response = await client.post(
        "/files/",
        json={"session_id": session.id, "path": remote_dir},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["path"] == remote_dir

    known_names = {"afile.txt", "Bfile.txt", "adir", "Zdir"}
    relevant = [entry for entry in data["entries"] if entry["name"] in known_names]

    assert [entry["name"] for entry in relevant] == ["adir", "Zdir", "afile.txt", "Bfile.txt"]

    for entry in relevant:
        assert entry["isDirectory"] == (entry["name"] in {"adir", "Zdir"})
        assert entry["path"] == posixpath.join(remote_dir, entry["name"])


@pytest.mark.asyncio
async def test_get_files_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/",
        json={"session_id": "unknown-session", "path": remote_dir},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_get_files_invalid_path(client, session, remote_dir):
    response = await client.post(
        "/files/",
        json={"session_id": session.id, "path": f"{remote_dir}/does-not-exist"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# ----------------------------------------------------------------------- #
# POST /api/files/download
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_download_file_success(client, session, raw_connection, remote_dir):
    path = f"{remote_dir}/greeting.txt"
    await raw_connection.run(f"printf 'hello world' > {path}", check=True)

    response = await client.post(
        "/files/download",
        json={"session_id": session.id, "path": path},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.content == b"hello world"
    assert "greeting.txt" in response.headers["content-disposition"]


@pytest.mark.asyncio
async def test_download_directory_as_zip(client, session, raw_connection, remote_dir):
    await raw_connection.run(
        f"mkdir -p {remote_dir}/sub && printf 'nested' > {remote_dir}/sub/inner.txt",
        check=True,
    )

    response = await client.post(
        "/files/download",
        json={"session_id": session.id, "path": remote_dir},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "application/zip"

    archive = zipfile.ZipFile(io.BytesIO(response.content))
    names = archive.namelist()

    assert any(name.endswith("sub/inner.txt") for name in names)


@pytest.mark.asyncio
async def test_download_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/download",
        json={"session_id": "unknown-session", "path": remote_dir},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_download_invalid_path(client, session, remote_dir):
    response = await client.post(
        "/files/download",
        json={"session_id": session.id, "path": f"{remote_dir}/does-not-exist"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# ----------------------------------------------------------------------- #
# POST /api/files/delete
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_delete_file_success(client, session, raw_connection, remote_dir):
    path = f"{remote_dir}/todelete.txt"
    await raw_connection.run(f"printf 'x' > {path}", check=True)

    response = await client.post(
        "/files/delete",
        json={"session_id": session.id, "path": path},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"path": path, "deleted": True}

    result = await raw_connection.run(f"test -e {path}", check=False)
    assert result.exit_status != 0


@pytest.mark.asyncio
async def test_delete_directory_recursive(client, session, raw_connection, remote_dir):
    await raw_connection.run(
        f"mkdir -p {remote_dir}/nested/inner && printf 'x' > {remote_dir}/nested/inner/f.txt",
        check=True,
    )

    response = await client.post(
        "/files/delete",
        json={"session_id": session.id, "path": f"{remote_dir}/nested"},
    )

    assert response.status_code == status.HTTP_200_OK

    result = await raw_connection.run(f"test -e {remote_dir}/nested", check=False)
    assert result.exit_status != 0


@pytest.mark.asyncio
async def test_delete_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/delete",
        json={"session_id": "unknown-session", "path": remote_dir},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_delete_invalid_path(client, session, remote_dir):
    response = await client.post(
        "/files/delete",
        json={"session_id": session.id, "path": f"{remote_dir}/does-not-exist"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# ----------------------------------------------------------------------- #
# POST /api/files/upload
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_upload_file_success(client: AsyncClient, session, raw_connection, remote_dir):
    response = await client.post(
        "/files/upload",
        data={"session_id": session.id, "path": remote_dir},
        files={"file": ("upload.txt", b"payload-content", "text/plain")},
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["uploaded"] is True
    assert body["path"] == f"{remote_dir}/upload.txt"

    result = await raw_connection.run(f"cat {remote_dir}/upload.txt", check=True)
    assert result.stdout == "payload-content"


@pytest.mark.asyncio
async def test_upload_destination_not_directory(client, session, raw_connection, remote_dir):
    await raw_connection.run(f"touch {remote_dir}/notadir", check=True)

    response = await client.post(
        "/files/upload",
        data={"session_id": session.id, "path": f"{remote_dir}/notadir"},
        files={"file": ("upload.txt", b"data", "text/plain")},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_upload_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/upload",
        data={"session_id": "unknown-session", "path": remote_dir},
        files={"file": ("upload.txt", b"data", "text/plain")},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ----------------------------------------------------------------------- #
# POST /api/files/create
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
@given(name=name_factory)
@settings(**my_hypothesis_settings)
async def test_create_file(client, session, remote_dir, name):
    response = await client.post(
        "/files/create",
        json={
            "session_id": session.id,
            "path": remote_dir,
            "name": name,
            "type": "File",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "path": posixpath.join(remote_dir, name),
        "type": "File",
        "created": True,
    }


@pytest.mark.asyncio
async def test_create_directory(client, session, raw_connection, remote_dir):
    response = await client.post(
        "/files/create",
        json={
            "session_id": session.id,
            "path": remote_dir,
            "name": "newdir",
            "type": "Directory",
        },
    )

    assert response.status_code == status.HTTP_200_OK

    result = await raw_connection.run(f"test -d {remote_dir}/newdir", check=False)
    assert result.exit_status == 0


@pytest.mark.asyncio
async def test_create_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/create",
        json={
            "session_id": "unknown-session",
            "path": remote_dir,
            "name": "x.txt",
            "type": "File",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_create_invalid_path(client, session, remote_dir):
    response = await client.post(
        "/files/create",
        json={
            "session_id": session.id,
            "path": f"{remote_dir}/does-not-exist",
            "name": "newdir",
            "type": "Directory",
        },
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# ----------------------------------------------------------------------- #
# POST /api/files/rename
# ----------------------------------------------------------------------- #

@pytest.mark.asyncio
async def test_rename_file_success(client, session, raw_connection, remote_dir):
    old_path = f"{remote_dir}/old.txt"
    await raw_connection.run(f"printf 'x' > {old_path}", check=True)

    response = await client.post(
        "/files/rename",
        json={"session_id": session.id, "path": old_path, "name": "new.txt"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "path": f"{remote_dir}/new.txt",
        "renamed": True,
    }

    old_exists = await raw_connection.run(f"test -e {old_path}", check=False)
    new_exists = await raw_connection.run(f"test -e {remote_dir}/new.txt", check=False)
    assert old_exists.exit_status != 0
    assert new_exists.exit_status == 0


@pytest.mark.asyncio
async def test_rename_empty_name(client, session, raw_connection, remote_dir):
    path = f"{remote_dir}/keep.txt"
    await raw_connection.run(f"printf 'x' > {path}", check=True)

    response = await client.post(
        "/files/rename",
        json={"session_id": session.id, "path": path, "name": "   "},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
@pytest.mark.parametrize("invalid_name", [".", ".."])
async def test_rename_dot_names(client, session, raw_connection, remote_dir, invalid_name):
    path = f"{remote_dir}/keep.txt"
    await raw_connection.run(f"printf 'x' > {path}", check=True)

    response = await client.post(
        "/files/rename",
        json={"session_id": session.id, "path": path, "name": invalid_name},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_rename_unknown_session(client, remote_dir):
    response = await client.post(
        "/files/rename",
        json={"session_id": "unknown-session", "path": remote_dir, "name": "x"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_rename_invalid_path(client, session, remote_dir):
    response = await client.post(
        "/files/rename",
        json={
            "session_id": session.id,
            "path": f"{remote_dir}/does-not-exist",
            "name": "new-name",
        },
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
