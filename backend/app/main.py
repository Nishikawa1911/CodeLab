"""
CodeLab Backend — қолданбаның кіру нүктесі (entry point).

Іске қосу:
    uvicorn app.main:app --reload

Swagger құжаттамасы: http://localhost:8000/docs
ReDoc құжаттамасы:   http://localhost:8000/redoc
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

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

    @app.get("/health", tags=["Health"], summary="Health-check (Docker/K8s үшін)")
    def health():
        return {"success": True, "data": {"status": "healthy"}}

    frontend = Path(settings.FRONTEND_DIST_DIR).resolve() if settings.FRONTEND_DIST_DIR else None
    if frontend and (frontend / "index.html").is_file():
        _mount_frontend(app, frontend)
        return app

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

    return app


def _mount_frontend(app: FastAPI, dist: Path) -> None:
    """
    React SPA-ны API-мен бір адрестен тарату: бар файл болса — сол файл,
    әйтпесе index.html (клиенттік маршруттар үшін, мыс. /app/courses).
    """
    index = dist / "index.html"
    reserved = (settings.API_V1_PREFIX.strip("/"), "docs", "redoc", "openapi.json")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path.split("/", 1)[0] in reserved:
            raise HTTPException(status_code=404)
        candidate = (dist / full_path).resolve()
        if full_path and candidate.is_file() and candidate.is_relative_to(dist):
            return FileResponse(candidate)
        return FileResponse(index, headers={"Cache-Control": "no-cache"})


app = create_app()
