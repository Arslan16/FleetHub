import httpx

from fastapi import HTTPException, status

from config import AUTHORIZE_SERVICE_URL, AGENT_GATEWAY_SERVICE_URL
from logger import logger


class HTTPClient:
    def __init__(
        self,
        auth_service_url: str,
        agent_gateway_service_url: str
    ):
        self.client: httpx.AsyncClient = httpx.AsyncClient()
        self.auth_service_url: str = auth_service_url
        self.agent_gateway_service_url: str = agent_gateway_service_url

    async def close(self):
        await self.client.aclose()

    async def authorize_user(
        self,
        cookies: dict[str, str]
    ) -> httpx.Response | None:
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
        try:
            return await self.client.post(
                url=f"{self.agent_gateway_service_url}/api/delete",
                json={
                    "id": server_id
                },
                cookies=cookies
            )
        except Exception as exc:
            logger.exception(exc, {"url": f"{self.agent_gateway_service_url}/api/delete"})


HTTP: HTTPClient = HTTPClient(
    auth_service_url=AUTHORIZE_SERVICE_URL,
    agent_gateway_service_url=AGENT_GATEWAY_SERVICE_URL
)
"Глобальный http клиент который используется для запросов в другие сервисы"
