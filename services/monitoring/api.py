from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from schemas import AgentMetricsRequest
from database_utils import MetricsManager
from dependencies import get_metrics_manager


api_rt: APIRouter = APIRouter(prefix="/api")


@api_rt.post("/get-metrics")
async def get_metrics_post_handler(
    data: AgentMetricsRequest,
    manager: MetricsManager = Depends(get_metrics_manager)
) -> JSONResponse:
    """
    Возвращает метрики агента за указанный промежуток времени.

    Получает идентификатор агента и длительность временного интервала
    из тела запроса и передает их менеджеру метрик для получения данных
    из TimescaleDB.

    Args:
        data (AgentMetricsRequest):
            Данные запроса, содержащие идентификатор агента и количество
            секунд, за которые необходимо получить метрики.

        manager (MetricsManager):
            Менеджер для выполнения операций с метриками в TimescaleDB.

    Returns:
        JSONResponse:
            Ответ со списком метрик агента и HTTP-статусом 200.
    """
    result: list[dict] = await manager.get_dict_metrics(
        agent_id=data.id,
        for_last_seconds=data.for_last_seconds
    )

    return JSONResponse(result, status_code=status.HTTP_200_OK)
