import httpx

from fastapi import HTTPException, status

from config import AUTHORIZE_SERVICE_URL


class HTTPClient:
    def __init__(self, auth_service_url: str):
        self.client: httpx.AsyncClient = httpx.AsyncClient()
        self.auth_service_url: str = auth_service_url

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


HTTP: HTTPClient = HTTPClient(
    auth_service_url=AUTHORIZE_SERVICE_URL
)
"Глобальный http клиент который используется для запросов в другие сервисы"
