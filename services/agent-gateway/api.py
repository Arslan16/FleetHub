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
from fastapi.responses import JSONResponse, FileResponse
from starlette import status

from database import AgentManager, OutboxManager
from dependencies import (
    authenticate_user,
    authenticate_agent,
    get_agent_manager,
    get_redis,
    get_rabbitmq_manager,
    get_outbox_manager,
    check_server_ownership
)
from http_client import HTTP
from logger import logger
from models import AgentTable
from rmq_manager import RabbitMQManager, RABBITMQ_METRICS_QUEUE
from schemas import (
    UserContext,
    ServerId,
    RegisterAgent,
    ServerUserInfo
)
from utils import generate_token_redis_key, generate_agent_uuid


api_rt: APIRouter = APIRouter(prefix="/api")
"Роутер отвечающий за API сервиса агентов. CRUD операции + регистрацию"


@api_rt.post("/gen-token", dependencies=[Depends(check_server_ownership)])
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
                agent_id: int | None = await manager.create_agent(
                    token=data.token,
                    server_id=server_data.server_id,
                    user_id=server_data.user_id
                )
                if agent_id is not None:
                    logger.info("Агент зарегистрирован!", {**log_data, "id": agent_id})
                    await redis.delete(data.token)
                    await redis.delete(generate_token_redis_key(server_data.user_id, server_data.server_id))
                    await HTTP.send_fleet_system_configuration_info(
                        server_id=server_data.server_id,
                        os=data.os,
                        ram_total=data.ram_total,
                        disk_total=data.disk_total,
                        cpu_cores=data.cpu_cores,
                        cpu_max_frequency=data.cpu_max_frequency
                    )
                    return JSONResponse({"ok": True}, status_code=status.HTTP_200_OK)
                else:
                    logger.error("Агента зарегистрировать не удалось!", log_data)
                    return JSONResponse(
                        {
                            "ok": False,
                            "error": "Internal server error"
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


@api_rt.post("/get-agent-info", dependencies=[Depends(check_server_ownership)])
async def get_token_post_handler(
    request: Request,
    data: ServerId,
    user: UserContext = Depends(authenticate_user),
    manager: AgentManager = Depends(get_agent_manager)
) -> JSONResponse:
    """
    Извлекает существующий токен из бд если он существует

    Args:
        request (Request): Текущий HTTP запрос
        data (ServerId): Идентификатор сервера для которого запрашивается токен
        user (UserContext): Информация о текущем авторизованном пользователе
        manager (AgentManager): Менеджер агентов для получения токена из базы данных

    Returns:
        JSONResponse:
            - 200 c ключами `ok` и `token` - в случае если токен найден в бд
            - 404 с ключами `ok` и `error` - в случае если токен не найден в бд
    """
    log_data: dict = {
        "request": logger.get_request_info(request),
        "server_id": data.id,
        "user_id": user.id
    }
    logger.info("Запрос на получение существующего токена агент", log_data)
    agent: AgentTable | None = await manager.get_agent_by_server_id(data.id)
    if agent is not None:
        logger.info("Отправлен существующий токен агента", log_data)
        return JSONResponse(
            {
                "ok": True,
                "token": agent.token.hex,
                "id": agent.id
            },
            status_code=status.HTTP_200_OK
        )
    return JSONResponse(
        {
            "ok": False,
            "error": "agent not found!"
        },
        status_code=status.HTTP_404_NOT_FOUND
    )


@api_rt.post("/heartbeat")
async def heartbeat_post_handler(
    request: Request,
    agent: AgentTable = Depends(authenticate_agent),
    rmq_manager: RabbitMQManager = Depends(get_rabbitmq_manager),
    outbox_manager: OutboxManager = Depends(get_outbox_manager)
) -> JSONResponse:
    """
    Перенаправляет данные о состоянии сервера от агента в очередь `rmq`

    Args:
        request (Request): Текущий HTTP запрос
        agent (AgentTable): Информация об агенте из базы даннных
        rmq_manager (RabbitMQManager): Менеджер RabbitMQ
        outbox_manager (OutboxManager): Менеджер Outbox таблицы

    Returns:
        JSONResponse:
        - 200: Дефолтный ответ для агента, отправляется в любом случае
    """
    json_data: dict = await request.json()
    proccessed_data: dict = {
        "agent_id": agent.id,
        "metrics": json_data
    }
    publish_result: bool = await rmq_manager.send_message_to_queue(
        queue_name=RABBITMQ_METRICS_QUEUE,
        message=proccessed_data,
        agent_id=agent.id
    )
    if publish_result is True:
        logger.info(
            "Сообщение отправлено в очередь RabbitMQ",
            {
                "agent_id": agent.id,
                "queue": RABBITMQ_METRICS_QUEUE
            }
        )
    else:
        await outbox_manager.create(
            agent_id=agent.id,
            payload=json_data,
            queue=RABBITMQ_METRICS_QUEUE
        )
        logger.info(
            "RabbitMQ не доступен! Создана запись в outbox",
            {
                "agent_id": agent.id,
                "queue": RABBITMQ_METRICS_QUEUE
            }
        )
    return JSONResponse(
        {
            "ok": True
        },
        status_code=status.HTTP_200_OK
    )


@api_rt.post("/revoke-token", dependencies=[Depends(check_server_ownership)])
async def revoke_token_post_handler(
    request: Request,
    data: ServerId,
    user: UserContext = Depends(authenticate_user),
    manager: AgentManager = Depends(get_agent_manager)
) -> JSONResponse:
    """
    Удаляет токен из базы данных, делая невозможность авторизацию агента

    Args:
        request (Request): Текущий HTTP запрос.
        data (ServerId): Идентификатор сервера, для которого создается токен.
        user (UserContext): Информация о текущем авторизованном пользователе.
        manager (AgentManager): Менеджер агентов для проверки существующих токенов.

    Returns:
        JSONResponse:

    """
    log_data: dict = {
        "request": logger.get_request_info(request),
        "server_id": data.id,
        "user_id": user.id
    }
    logger.info("Запрос на отзыв токена", log_data)
    if await manager.is_user_agent_owner(data.id, user.id):
        result: bool = await manager.revoke_agent_by_server_id(data.id, user.id)
        if result is True:
            logger.info("Агент удален! Токен отозван", log_data)
            return JSONResponse(
                {
                    "ok": True
                },
                status_code=status.HTTP_200_OK
            )
        else:
            logger.error("Ошибка! Удалить агента и отозвать токен не удалось!", log_data)
            return JSONResponse(
                {
                    "ok": False,
                    "error": "Internal Server Error"
                },
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    logger.error("Пользователь не является хозяином агента", log_data)
    return JSONResponse(
        {
            "ok": False,
            "error": "User Is Mot Agent Owner"
        },
        status_code=status.HTTP_403_FORBIDDEN
    )


@api_rt.get("/download")
async def download_get_handler(
    request: Request
):
    """
    """
    logger.info("Запрос на загрузку агента!", logger.get_request_info(request))
    return FileResponse("./artifacts/fleethub-agent", filename="fleethub-agent", media_type="application/octet-stream")


@api_rt.post("/delete")
async def delete_agent_post_handler(
    request: Request,
    data: ServerId,
    user: UserContext = Depends(authenticate_user),
    manager: AgentManager = Depends(get_agent_manager)
):
    """

    """
    log_data: dict = {
        "request": logger.get_request_info(request),
        "server_id": data.id,
        "user_id": user.id
    }
    logger.info("Запрос на удаление агента", log_data)
    result: bool = await manager.delete_agent_by_server_id(data.id)
    return JSONResponse(
        {
            "ok": result
        }
    )


__all__: list[str] = [
    "api_rt"
]
