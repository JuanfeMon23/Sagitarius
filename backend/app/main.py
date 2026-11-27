from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.health import router as health_router
from app.modules.exercises.router import router as exercises_router
from app.modules.progress.router import router as progress_router
from app.modules.progress.router import template_router
from app.modules.routines.router import router as routines_router
from app.modules.sessions.router import router as sessions_router
from app.modules.sessions.router import sets_router


def create_app() -> FastAPI:
    app = FastAPI(title="Sagitarius API", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
    )
    register_exception_handlers(app)

    api_v1 = APIRouter(prefix="/api/v1")
    for router in (
        health_router,
        exercises_router,
        routines_router,
        sessions_router,
        sets_router,
        progress_router,
        template_router,
    ):
        api_v1.include_router(router)
    app.include_router(api_v1)
    return app


app = create_app()
