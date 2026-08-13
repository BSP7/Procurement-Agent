import time
import uuid

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.trace import router as trace_router
from app.api.health import health_router
from app.api.router import api_router
from app.api.security import security_router
from app.api.stream import stream_router
from app.core.config import settings
from app.infrastructure.monitoring.telemetry import TelemetryService
from app.utils.exceptions import ProcurementException
from app.utils.logger import correlation_id_var, logger

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Agentic AI Procurement Platform API",
)

TelemetryService.setup_telemetry(app)


@app.middleware("http")
async def add_correlation_id_and_log(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    correlation_id_var.set(correlation_id)

    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")

    response = await call_next(request)

    process_time = time.time() - start_time
    response.headers["X-Correlation-ID"] = correlation_id

    logger.info(
        f"Completed request: {request.method} {request.url.path}",
        extra={"status": response.status_code, "latency": process_time},
    )
    return response


@app.exception_handler(ProcurementException)
async def procurement_exception_handler(request: Request, exc: ProcurementException):
    logger.error(f"ProcurementException: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "correlation_id": correlation_id_var.get()},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled Exception: {exc!s}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "correlation_id": correlation_id_var.get(),
        },
    )


if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(health_router, prefix="/api/v1")
app.include_router(stream_router, prefix="/api/v1")
app.include_router(trace_router, prefix="/api/v1")
app.include_router(security_router, prefix="/api/v1")
