from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from starlette import status

from database_utils import AgentManager
from dependencies import (
    auto_upsert_user,
    authenticate_user
)
from schemas import (
    UserContext
)
from logger import logger
from models import AgentTable


api_rt: APIRouter = APIRouter(prefix="/api", dependencies=[Depends(auto_upsert_user)])
"Роутер отвечающий за API сервиса агентов. CRUD операции + регистрацию"

