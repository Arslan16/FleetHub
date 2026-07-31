import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from sqlalchemy.ext.asyncio import close_all_sessions

from contextlib import asynccontextmanager

from api import api_rt
from config import (
    ASYNC_ENGINE,
    PROJECT_NAME,
    HOST,
    PORT,
    limiter
)
from models import Table
from logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with ASYNC_ENGINE.begin() as conn:
        await conn.run_sync(Table.metadata.create_all)
    logger.info(f"{PROJECT_NAME} has started!")
    yield

    await close_all_sessions()
    await ASYNC_ENGINE.dispose()


app: FastAPI = FastAPI(
    lifespan=lifespan,
    root_path=f"/{PROJECT_NAME}",
    openapi_url=None,
    docs_url=None,
    redoc_url=None,
    swagger_ui_oauth2_redirect_url=None
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def exception_handler(request: Request, exc: Exception):
    logger.exception(exc, logger.get_request_info(request))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )


app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_rt) # prefix "/api"


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=int(PORT))
