"""
Модуль HTTP-клиента для взаимодействия сервиса Fleet с внутренними сервисами.

Содержит клиент для:
    - проверки авторизации пользователей через сервис Authorize;
    - удаления токена агента через сервис Agent Gateway.
"""
import httpx

from fastapi import HTTPException, status

from config import AUTHORIZE_SERVICE_URL, FLEET_SERVICE_URL


class HTTPClient:
    """
    HTTP-клиент для взаимодействия сервиса Fleet с внутренними сервисами.

    Args:
        auth_service_url (str): URL сервиса авторизации.
        agent_gateway_service_url (str): URL сервиса Agent Gateway.
    """

    def __init__(
        self,
        auth_service_url: str,
        fleet_service_url: str
    ):
        """
        Инициализирует HTTP-клиент с адресами внутренних сервисов.

        Args:
            auth_service_url (str): URL сервиса авторизации.
            agent_gateway_service_url (str): URL сервиса Agent Gateway.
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
            cookies (dict[str, str]): Cookies текущего HTTP-запроса.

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


HTTP: HTTPClient = HTTPClient(
    auth_service_url=AUTHORIZE_SERVICE_URL,
    fleet_service_url=FLEET_SERVICE_URL
)
"Глобальный HTTP-клиент, который используется для запросов в другие сервисы"

