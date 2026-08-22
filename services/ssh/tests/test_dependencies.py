"""
Тесты dependencies.py сервиса ssh.
"""
from config import SSH_MANAGER
from dependencies import get_ssh_manager
from ssh_manager import SSHManager


def test_get_ssh_manager_returns_global_manager():
    result = get_ssh_manager()

    assert result is SSH_MANAGER
    assert isinstance(result, SSHManager)
