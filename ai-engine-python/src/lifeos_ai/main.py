import logging\nimport time

from fastapi import FastAPI

from lifeos_ai.api.routes.agents import router as agents_router
from lifeos_ai.api.routes.evaluation import router as evaluation_router
from lifeos_ai.api.routes.health import router as health_router
from lifeos_ai.api.routes.knowledge import router as knowledge_router
from lifeos_ai.api.routes.memory import router as memory_router
from lifeos_ai.api.routes.ml import router as ml_router
from lifeos_ai.api.routes.observability import router as observability_router
from lifeos_ai.api.routes.multimodal import router as multimodal_router
from lifeos_ai.api.routes.planner import router as planner_router
from lifeos_ai.api.routes.task_interpretation import router as task_router
from lifeos_ai.core.config import get_settings\nfrom lifeos_ai.services.observability import record_http_request


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
    app = FastAPI(
        title="LifeOS AI Service",
        description="Internal AI capabilities for LifeOS AI",
        version="0.7.0",
        docs_url="/docs" if settings.environment == "development" else None,
        redoc_url="/redoc" if settings.environment == "development" else None,
        openapi_url="/openapi.json" if settings.environment == "development" else None,
    )
    app.include_router(health_router)
    app.include_router(task_router)
    app.include_router(planner_router)
    app.include_router(evaluation_router)
    app.include_router(knowledge_router)
    app.include_router(memory_router)
    app.include_router(agents_router)
    app.include_router(ml_router)
    app.include_router(observability_router)\n\n    @app.middleware("http")\n    async def capture_request_metrics(request, call_next):\n        started = time.perf_counter()\n        response = await call_next(request)\n        record_http_request(request.method, request.url.path, response.status_code, (time.perf_counter() - started) * 1000)\n        return response
    app.include_router(multimodal_router)

    @app.get("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {"service": settings.service_name, "status": "UP"}

    return app


app = create_app()
