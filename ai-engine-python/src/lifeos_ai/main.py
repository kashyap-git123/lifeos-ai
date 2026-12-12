import logging
import time

from fastapi import FastAPI, Request

from lifeos_ai.api.routes.agents import router as agents_router
from lifeos_ai.api.routes.evaluation import router as evaluation_router
from lifeos_ai.api.routes.health import router as health_router
from lifeos_ai.api.routes.knowledge import router as knowledge_router
from lifeos_ai.api.routes.memory import router as memory_router
from lifeos_ai.api.routes.ml import router as ml_router
from lifeos_ai.api.routes.phase13 import router as phase13_router
from lifeos_ai.api.routes.phase14 import router as phase14_router
from lifeos_ai.api.routes.planner import router as planner_router
from lifeos_ai.api.routes.task_interpretation import router as task_router
from lifeos_ai.core.config import get_settings
from lifeos_ai.services.observability import record_request


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
    app = FastAPI(
        title="LifeOS AI Service",
        description="Internal AI capabilities for LifeOS AI",
        version="0.8.0",
        docs_url="/docs" if settings.environment == "development" else None,
        redoc_url="/redoc" if settings.environment == "development" else None,
        openapi_url="/openapi.json" if settings.environment == "development" else None,
    )
    for router in (
        health_router,
        task_router,
        planner_router,
        evaluation_router,
        knowledge_router,
        memory_router,
        agents_router,
        ml_router,
        phase13_router,
        phase14_router,
    ):
        app.include_router(router)

    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next):
        started = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            record_request(request.url.path, status, (time.perf_counter() - started) * 1000)

    @app.get("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {"service": settings.service_name, "status": "UP"}

    return app
