"""
Модуль API маршрутов сервиса Agent Gateway.

Содержит HTTP-эндпоинты для управления регистрацией агентских клиентов:
- генерация временных токенов регистрации агентов;
- регистрация агентов по одноразовому токену;
- взаимодействие с Redis для хранения временных данных регистрации;
- сохранение зарегистрированных агентов в PostgreSQL.

Доступные маршруты:
    POST /api/gen-token:
        Создание токена регистрации агента для указанного сервера.
        Используется пользователем для привязки нового агента.

    POST /api/register:
        Регистрация агента по ранее созданному токену.
        Создает запись агента в базе данных и удаляет использованный токен.

Использует:
    - AgentManager для работы с данными агентов;
    - Redis для временного хранения регистрационных токенов;
    - JWT-аутентификацию через сервис авторизации;
    - Pydantic модели для валидации входных данных.
"""
from pydantic import ValidationError
from redis.asyncio import Redis
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from starlette import status

from database_utils import AgentManager
from dependencies import (
    authenticate_user,
    get_redis,
    get_agent_manager
)
from schemas import (
    UserContext,
    ServerId,
    RegisterAgent,
    ServerUserInfo
)
from logger import logger
from utils import generate_token_redis_key, generate_agent_uuid


api_rt: APIRouter = APIRouter(prefix="/api")
"Роутер отвечающий за API сервиса агентов. CRUD операции + регистрацию"


@api_rt.post("/gen-token")
async def generate_token_get_handler(
    request: Request,
    data: ServerId,
    user: UserContext = Depends(authenticate_user),
    redis: Redis = Depends(get_redis),
    manager: AgentManager = Depends(get_agent_manager)
):
    """
    Создает новый токен регистрации агента для указанного сервера.
    Если для пользователя и сервера уже существует активный токен,
    возвращает существующий токен вместо создания нового.

    Args:
        request (Request): Текущий HTTP запрос.
        data (ServerId): Идентификатор сервера, для которого создается токен.
        user (UserContext): Информация о текущем авторизованном пользователе.
        redis (Redis): Клиент Redis для хранения временных токенов регистрации.
        manager (AgentManager): Менеджер агентов для проверки существующих токенов.

    Returns:
        JSONResponse:
            Объект с токеном регистрации агента.
    """
    log_data: dict = {
        "request": logger.get_request_info(request),
        "user_id": user.id,
        "server_id": data.id
    }
    logger.info("Запрос на создание токена", log_data)
    redis_key: str = generate_token_redis_key(
        user.id,
        data.id
    )
    raw_token: str = await redis.get(redis_key)
    if raw_token:
        logger.info("Отправлен существующий токен", log_data)
        return JSONResponse(
            {
                "token": str(raw_token)
            },
            status_code=status.HTTP_200_OK
        )

    new_token: str = generate_agent_uuid()
    while await manager.is_token_exists(new_token):
        new_token: str = generate_agent_uuid()

    async with redis.pipeline() as pipe:
        pipe.set(redis_key, new_token, ex=30 * 60)
        pipe.set(
            new_token,
            ServerUserInfo(
                user_id=user.id,
                server_id=data.id
            ).model_dump_json(),
            ex=30 * 60,
        )
        await pipe.execute()
    logger.info("Сгенерирован новый токен регистрации", log_data)
    return JSONResponse(
        {
            "token": new_token
        },
        status_code=status.HTTP_200_OK
    )


@api_rt.post("/register")
async def register_agent_post_handler(
    request: Request,
    data: RegisterAgent,
    redis: Redis = Depends(get_redis),
    manager: AgentManager = Depends(get_agent_manager)
) -> JSONResponse:
    """
    Регистрирует новый агент в системе по переданному регистрационному токену.

    Получает данные пользователя и сервера, связанные с токеном в Redis,
    создает запись агента в базе данных и удаляет использованный токен
    после успешной регистрации.

    Args:
        request (Request): Текущий HTTP запрос.
        data (RegisterAgent): Данные регистрации агента, содержащие токен.
        user (UserContext): Информация о текущем авторизованном пользователе.
        redis (Redis): Клиент Redis для получения и удаления временных данных регистрации.
        manager (AgentManager): Менеджер агентов для создания записи в базе данных.

    Returns:
        JSONResponse:
            Ответ с результатом регистрации агента:
                - ok=True если агент успешно зарегистрирован.
                - ok=False и описание ошибки если токен недействителен или регистрация не выполнена.
            Коды:
                - 200: `OK` агент зарегестрирован
                - 401: Данные о пользователе и сервере не обнаружены. У токена истек срок действия
                - 409: Агент с такими данными уже существует
                - 500: Ошибка которая возникла при попытке создать запись в бд об агенте
    """
    log_data: dict = {
        "request": logger.get_request_info(request)
    }
    raw_server_data: bytes | str | None = await redis.get(data.token)
    if isinstance(raw_server_data, str):
        try:
            server_data: ServerUserInfo = ServerUserInfo.model_validate_json(raw_server_data)
            if not await manager.is_agent_exists(server_data.server_id, data.token):
                agent_id: int | None = await manager.create_agent(data.token, server_data.server_id)
                if agent_id is not None:
                    logger.info("Агент зарегистрирован!", {**log_data, "id": agent_id})
                    await redis.delete(data.token)
                    await redis.delete(generate_token_redis_key(server_data.user_id, server_data.server_id))
                    return JSONResponse({"ok": True}, status_code=status.HTTP_200_OK)
                else:
                    logger.error("Агента зарегистрировать не удалось!", log_data)
                    return JSONResponse(
                        {
                            "ok": False,
                            "error": "Enternal server error"
                        },
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
            else:
                logger.error("Агент уже существует!", log_data)
                return JSONResponse(
                    {
                        "ok": False,
                        "error": "Agent already exists"
                    },
                    status_code=status.HTTP_409_CONFLICT
                )
        except ValidationError as exc:
            logger.exception(exc)

    logger.error(
        "Не удалось получить информацию о пользователе и сервере по токену!",
        {
            **log_data,
            "data_is_none": not bool(raw_server_data)
        }
    )
    return JSONResponse(
        {
            "ok": False,
            "error": "Token undefined or expired"
        },
        status_code=status.HTTP_401_UNAUTHORIZED
    )


__all__: list[str] = [
    "api_rt"
]
