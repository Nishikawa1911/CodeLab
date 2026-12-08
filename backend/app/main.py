"""
CodeLab Backend — қолданбаның кіру нүктесі (entry point).

Іске қосу:
    uvicorn app.main:app --reload

Swagger құжаттамасы: http://localhost:8000/docs
ReDoc құжаттамасы:   http://localhost:8000/redoc
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers

# models/__init__.py барлық SQLAlchemy модельдерін импорттап, Base.metadata-ны толтырады
import app.models  # noqa: F401


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description=(
            "«Программалау пәнінен виртуалды зертхана құру» жобасының REST API. "
            "Студенттерге код жазу, орындау, тапсыру және AI көмекшісінен "
            "түсіндірме алу мүмкіндігін береді."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/", tags=["Health"], summary="API дұрыс жұмыс істеп тұрғанын тексеру")
    def root():
        return {
            "success": True,
            "data": {
                "name": settings.APP_NAME,
                "status": "ok",
                "docs": "/docs",
                "api_prefix": settings.API_V1_PREFIX,
            },
        }

    @app.get("/health", tags=["Health"], summary="Health-check (Docker/K8s үшін)")
    def health():
        return {"success": True, "data": {"status": "healthy"}}

    return app


app = create_app()
