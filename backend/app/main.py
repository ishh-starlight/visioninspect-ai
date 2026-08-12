"""
VisionInspect AI — FastAPI application entry point.
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.routers import admin, auth, inspections, products
from app.services.seed_service import seed_products, seed_roles


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: ensure upload dir exists, create tables, and seed default roles/products."""
    settings = get_settings()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_roles(db)
        seed_products(db)
    finally:
        db.close()

    yield


def create_app() -> FastAPI:
    """Application factory."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="AI-powered manufacturing defect detection and quality inspection platform",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Serve uploaded images (swap to CDN/S3 in production)
    upload_path = Path(settings.upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(upload_path)), name="uploads")

    app.include_router(auth.router)
    app.include_router(admin.router)
    app.include_router(inspections.router)
    app.include_router(products.router)

    @app.get("/health")
    def health_check():
        return {"status": "ok", "app": settings.app_name}

    return app


app = create_app()
