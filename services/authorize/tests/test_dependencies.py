from datetime import timedelta
from fastapi import Request

from config import settings
from dependencies import get_current_user
from schemas import UserContext

from utils import (
    create_access_token
)


def test_get_current_user_success():
    token = create_access_token(
        {
            "id": 1,
            "role": "admin",
            "login": "arslan"
        },
        expires_delta=timedelta(seconds=settings.jwt_exp_time)
    )
    headers = []
    payload = {"access_token": token}
    cookie = "; ".join(
        f"{key}={value}"
        for key, value in payload.items()
    )
    headers.append((b"cookie", cookie.encode()))

    request = Request({
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": headers,
        "query_string": b""
    })
    result = get_current_user(request)

    assert isinstance(result, UserContext)
    assert result.id == 1
    assert result.role == "admin"
    assert result.login == "arslan"
