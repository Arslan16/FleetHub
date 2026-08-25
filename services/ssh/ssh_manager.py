"""
Модуль управления SSH-сессиями пользователей.

Отвечает за создание, хранение, переиспользование и корректное закрытие
SSH-подключений (и производных от них SFTP-клиентов), которые используются
остальными частями сервиса (терминал через WebSocket, файловый менеджер).
"""

import asyncio
import asyncssh
import base64
import contextlib
import json
import uuid

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from schemas import SSHCredentials


@dataclass
class SSHSession:
    """Обёртка над одним SSH-подключением пользователя.

    Хранит само подключение (`connection`) и, при необходимости, лениво
    созданный поверх него SFTP-клиент (`sftp`). SFTP-клиент переиспользуется
    между запросами, но при возникновении протокольной ошибки (например,
    `asyncssh.sftp.SFTPBadMessage`, означающей, что клиент и сервер потеряли
    синхронизацию по SFTP-протоколу) он считается непригодным и должен быть
    пересоздан — иначе все последующие операции будут падать с той же
    ошибкой, даже если исходная проблема была разовой.

    Attributes:
        id (str): Уникальный идентификатор сессии.
        connection (asyncssh.SSHClientConnection): Активное SSH-подключение.
        sftp (Optional[asyncssh.SFTPClient]): Закэшированный SFTP-клиент,
            либо None, если он ещё не создавался или был признан невалидным.
    """

    id: str
    connection: asyncssh.SSHClientConnection
    sftp: asyncssh.SFTPClient | None = None
    _sftp_lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)

    async def get_sftp(self) -> asyncssh.SFTPClient:
        """Возвращает рабочий SFTP-клиент для этой сессии.

        Если клиент ещё не создан — создаёт его. Создание защищено
        асинхронной блокировкой, чтобы при параллельных запросах (например,
        одновременный просмотр каталога и скачивание файла) не создавалось
        несколько независимых SFTP-каналов поверх одного SSH-соединения,
        что приводит к рассинхронизации и ошибкам вида `SFTPBadMessage`.

        Returns:
            asyncssh.SFTPClient: Готовый к использованию SFTP-клиент.

        Raises:
            asyncssh.Error: Если запустить SFTP-подсистему не удалось.
        """
        if self.sftp is not None:
            return self.sftp

        async with self._sftp_lock:
            # Пока ждали лок, клиент мог быть создан другой корутиной.
            if self.sftp is None:
                self.sftp = await self.connection.start_sftp_client()

        return self.sftp

    async def invalidate_sftp(self) -> None:
        """Помечает текущий SFTP-клиент как непригодный и закрывает его.

        Вызывается после протокольных ошибок (`asyncssh.sftp.SFTPError` и
        наследники, включая `SFTPBadMessage`), чтобы следующий вызов
        `get_sftp()` создал новый, "чистый" SFTP-канал вместо повторного
        использования десинхронизированного. Без этого одна протокольная
        ошибка "залипает" на сессии навсегда.
        """
        async with self._sftp_lock:
            if self.sftp is not None:
                old_sftp = self.sftp
                self.sftp = None

                with contextlib.suppress(asyncssh.Error, OSError):
                    old_sftp.exit()
                    await old_sftp.wait_closed()

    async def close(self) -> None:
        """Закрывает SFTP-клиент (если создан) и само SSH-подключение.

        Гарантированно освобождает сетевые ресурсы сессии. Ошибки при
        закрытии подавляются, так как на этом этапе они уже не влияют на
        корректность работы приложения.
        """
        async with self._sftp_lock:
            if self.sftp is not None:
                with contextlib.suppress(asyncssh.Error, OSError):
                    self.sftp.exit()
                self.sftp = None

        self.connection.close()

        with contextlib.suppress(asyncssh.Error, OSError):
            await self.connection.wait_closed()


class SSHManager:
    """Реестр активных SSH-сессий приложения.

    Хранит соответствие `session_id -> SSHSession` и предоставляет методы
    для подключения, получения и закрытия сессий. Единственный экземпляр
    этого класса живёт на протяжении всего времени работы приложения
    (см. `config.SSH_MANAGER`).
    """

    def __init__(self) -> None:
        """Инициализирует пустой реестр сессий."""
        self._sessions: dict[str, SSHSession] = {}
        self.default_rsa_key_exponent: int = 65537
        self.default_key_length: int = 3072
        current_dir: Path = Path(__file__).resolve().parent
        self.PUBLIC_KEY, self.PRIVATE_KEY = self.load_or_generate_encryption_keys(
            private_key_file=f"{current_dir}/private.key",
            public_key_file=f"{current_dir}/public.key"
        )

    async def connect(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
    ) -> SSHSession:
        """Устанавливает новое SSH-подключение и регистрирует сессию.

        Args:
            host (str): Адрес удалённого сервера.
            port (int): Порт SSH-сервера.
            username (str): Имя пользователя для аутентификации.
            password (str): Пароль пользователя.

        Returns:
            SSHSession: Новая зарегистрированная сессия.

        Raises:
            asyncssh.Error: Если подключиться или авторизоваться не удалось.
            OSError: При сетевых ошибках соединения.
        """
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
        """Возвращает сессию по идентификатору.

        Args:
            session_id (str): Идентификатор искомой сессии.

        Returns:
            SSHSession | None: Найденная сессия либо None, если сессия
            с таким идентификатором не зарегистрирована (не найдена или
            уже закрыта).
        """
        return self._sessions.get(session_id)

    async def close(self, session_id: str) -> None:
        """Закрывает и удаляет сессию из реестра.

        Args:
            session_id (str): Идентификатор сессии, которую нужно закрыть.
        """
        session = self._sessions.pop(session_id, None)

        if session is not None:
            await session.close()

    async def close_all(self) -> None:
        """Закрывает и удаляет все активные сессии.

        Используется, например, при остановке приложения, чтобы корректно
        освободить все открытые SSH-подключения.
        """
        sessions = list(self._sessions.items())

        self._sessions.clear()

        for _, session in sessions:
            await session.close()

    def gen_session_id(self) -> str:
        """Генерирует уникальный (в рамках текущего реестра) идентификатор.

        Returns:
            str: Идентификатор сессии, гарантированно не занятый на момент
            вызова.
        """
        session_id = uuid.uuid4().hex
        while session_id in self._sessions:
            session_id = uuid.uuid4().hex
        return session_id

    def load_or_generate_encryption_keys(
        self,
        private_key_file: str,
        public_key_file: str,
    ) -> tuple[str, rsa.RSAPrivateKey]:
        """
        Загружает существующую пару RSA-ключей или генерирует новую.

        Args:
            private_key_file: Путь к приватному ключу.
            public_key_file: Путь к публичному ключу.

        Returns:
            Кортеж из публичного ключа в PEM-формате
            и приватного RSA-ключа.
        """
        if (
            Path(private_key_file).exists()
            and Path(public_key_file).exists()
        ):
            with open(private_key_file, "rb") as file:
                private_key = serialization.load_pem_private_key(
                    file.read(),
                    password=None,
                )

            with open(public_key_file, "rb") as file:
                public_key = serialization.load_pem_public_key(
                    file.read(),
                )

        else:
            private_key = rsa.generate_private_key(
                public_exponent=self.default_rsa_key_exponent,
                key_size=self.default_key_length,
            )

            public_key = private_key.public_key()

            with open(private_key_file, "wb") as file:
                file.write(
                    private_key.private_bytes(
                        encoding=serialization.Encoding.PEM,
                        format=serialization.PrivateFormat.PKCS8,
                        encryption_algorithm=serialization.NoEncryption(),
                    )
                )

            with open(public_key_file, "wb") as file:
                file.write(
                    public_key.public_bytes(
                        encoding=serialization.Encoding.PEM,
                        format=serialization.PublicFormat.SubjectPublicKeyInfo,
                    )
                )

        public_key_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8")

        return public_key_pem, private_key

    def encrypt_credentials(
        self,
        credentials: dict[str, Any],
    ) -> str:
        """
        Шифрует credentials публичным RSA-ключом SSH-сервиса.

        Args:
            credentials: Данные для подключения к SSH-серверу.

        Returns:
            Base64-строка с зашифрованными credentials.
        """
        public_key = serialization.load_pem_public_key(
            self.PUBLIC_KEY.encode("utf-8"),
        )

        encrypted_data = public_key.encrypt(
            json.dumps(credentials).encode("utf-8"),
            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256(),
                ),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

        return base64.b64encode(encrypted_data).decode("utf-8")

    def decrypt_credentials(
        self,
        encrypted_credentials: str,
    ) -> SSHCredentials:
        """
        Расшифровывает credentials сервера, зашифрованные
        публичным RSA-ключом SSH-сервиса.

        Args:
            encrypted_credentials: Credentials в формате
                base64-строки, зашифрованные публичным ключом.

        Returns:
            Расшифрованные credentials.

        Raises:
            ValueError: Если данные невозможно расшифровать
                или они имеют некорректный формат.
        """
        try:
            encrypted_data = base64.b64decode(
                encrypted_credentials,
            )

            decrypted_data = self.PRIVATE_KEY.decrypt(
                encrypted_data,
                padding.OAEP(
                    mgf=padding.MGF1(
                        algorithm=hashes.SHA256(),
                    ),
                    algorithm=hashes.SHA256(),
                    label=None,
                ),
            )

            return SSHCredentials.model_validate_json(decrypted_data.decode("utf-8"))

        except (
            ValueError,
            TypeError,
            json.JSONDecodeError,
        ) as exc:
            raise ValueError(
                "Invalid encrypted credentials",
            ) from exc


__all__: list[str] = [
    "SSHSession",
    "SSHManager",
]
