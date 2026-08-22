"""
Модуль HTTP-клиента для взаимодействия сервиса Fleet с внутренними сервисами.

Содержит клиент для:
    - проверки авторизации пользователей через сервис Authorize;
    - удаления токена агента через сервис Agent Gateway.
"""
import httpx

from fastapi import HTTPException, status

from config import AUTHORIZE_SERVICE_URL, AGENT_GATEWAY_SERVICE_URL
from logger import logger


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
        agent_gateway_service_url: str
    ):
        """
        Инициализирует HTTP-клиент с адресами внутренних сервисов.

        Args:
            auth_service_url (str): URL сервиса авторизации.
            agent_gateway_service_url (str): URL сервиса Agent Gateway.
        """
        self.client: httpx.AsyncClient = httpx.AsyncClient()
        self.auth_service_url: str = auth_service_url
        self.agent_gateway_service_url: str = agent_gateway_service_url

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

    async def delete_agent(
        self,
        server_id: int,
        cookies: dict[str, str]
    ):
        """
        Запрашивает у Agent Gateway удаление токена агента сервера.

        Args:
            server_id (int): Идентификатор сервера.
            cookies (dict[str, str]): Cookies текущего HTTP-запроса.

        Returns:
            httpx.Response: Ответ сервиса Agent Gateway.
            None: Если при отправке запроса произошла ошибка.
        """
        try:
            return await self.client.post(
                url=f"{self.agent_gateway_service_url}/api/revoke-token",
                json={
                    "id": server_id
                },
                cookies=cookies
            )
        except Exception as exc:
            logger.exception(
                exc,
                {
                    "url": (
                        f"{self.agent_gateway_service_url}"
                        "/api/revoke-token"
                    )
                }
            )


HTTP: HTTPClient = HTTPClient(
    auth_service_url=AUTHORIZE_SERVICE_URL,
    agent_gateway_service_url=AGENT_GATEWAY_SERVICE_URL
)
"Глобальный HTTP-клиент, который используется для запросов в другие сервисы"
