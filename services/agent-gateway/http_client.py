"""
Модуль HTTP-клиента для взаимодействия с внутренними сервисами FleetHub.

Содержит глобальный экземпляр HTTP-клиента для:
    - проверки авторизации пользователей;
    - проверки принадлежности серверов пользователям;
    - передачи информации о конфигурации сервера в Fleet.
"""
import httpx

from fastapi import HTTPException, status

from config import AUTHORIZE_SERVICE_URL, FLEET_SERVICE_URL, FLEET_SHARED_SECRET
from logger import logger


class HTTPClient:
    """
    HTTP-клиент для взаимодействия с внутренними сервисами FleetHub.

    Использует единый экземпляр `httpx.AsyncClient` для выполнения
    асинхронных HTTP-запросов между сервисами.
    """

    def __init__(
        self,
        auth_service_url: str,
        fleet_service_url: str
    ):
        """
        Инициализирует HTTP-клиент с адресами внутренних сервисов.

        Args:
            auth_service_url: URL сервиса авторизации.
            fleet_service_url: URL сервиса Fleet.
        """
        self.client: httpx.AsyncClient = httpx.AsyncClient()
        self.auth_service_url: str = auth_service_url
        self.fleet_service_url: str = fleet_service_url

    async def close(self):
        """
        Закрывает HTTP-клиент и освобождает используемые им ресурсы.
        """
        await self.client.aclose()

    async def authorize_user(
        self,
        cookies: dict[str, str]
    ) -> httpx.Response | None:
        """
        Запрашивает у сервиса авторизации проверку авторизации пользователя.

        Args:
            cookies: Cookies текущего HTTP-запроса.

        Raises:
            HTTPException:
                - 503: сервис авторизации недоступен.

        Returns:
            httpx.Response: Ответ сервиса авторизации.
        """
        try:
            return await self.client.post(
                url=f"{self.auth_service_url}/api/check",
                cookies=cookies
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authorization service unavailable"
            ) from exc

    async def check_server_ownership(
        self,
        server_id: int,
        cookies: dict[str, str]
    ) -> httpx.Response | None:
        """
        Проверяет через сервис Fleet принадлежность сервера пользователю.

        Args:
            server_id: Идентификатор сервера.
            cookies: Cookies текущего HTTP-запроса.

        Raises:
            HTTPException:
                - 503: сервис Fleet недоступен.

        Returns:
            httpx.Response: Ответ сервиса Fleet.
        """
        try:
            return await self.client.post(
                url=f"{self.fleet_service_url}/api/check-ownership",
                json={
                    "id": server_id
                },
                cookies=cookies
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Fleet service unavailable",
            ) from exc

    async def send_fleet_system_configuration_info(
        self,
        server_id: int,
        os: str,
        ram_total: int,
        disk_total: int,
        cpu_cores: int,
        cpu_max_frequency: int
    ) -> httpx.Response | None:
        """
        Передает в сервис Fleet информацию о системной конфигурации сервера.

        Args:
            server_id: Идентификатор сервера.
            os: Название операционной системы.
            ram_total: Общий объем оперативной памяти в байтах.
            disk_total: Общий объем дискового пространства в байтах.
            cpu_cores: Количество ядер процессора.
            cpu_max_frequency: Максимальная частота процессора в герцах.

        Returns:
            httpx.Response: Ответ сервиса Fleet.

        Raises:
            Exception: Любая ошибка при отправке данных логируется.
        """
        try:
            return await self.client.post(
                url=f"{self.fleet_service_url}/internal/update-system-info",
                json={
                    "id": server_id,
                    "os": os,
                    "ram_total": ram_total,
                    "disk_total": disk_total,
                    "cpu_cores": cpu_cores,
                    "cpu_max_frequency": cpu_max_frequency
                },
                headers={"Authorization": f"Bearer {FLEET_SHARED_SECRET}"}
            )
        except Exception as exc:
            logger.exception(exc)


HTTP: HTTPClient = HTTPClient(
    auth_service_url=AUTHORIZE_SERVICE_URL,
    fleet_service_url=FLEET_SERVICE_URL
)
