"""
CanteenAI Backend API Application Entrypoint
Smart Campus Food Demand Forecasting System
"""

import logging
import time
from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import engine, get_db
from app.database.base import Base
import app.models  # Ensures all models are registered on Base.metadata
from app.api.routes import api_router
from app.services.forecast_service import DEFAULT_ARTIFACT_PATH

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("canteenai.api")

# Auto-create tables if running locally without manual alembic invocation
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API services for CanteenAI – Smart Campus Food Demand Forecasting",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Structured request logging without exposing sensitive headers, tokens, or passwords."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    logger.info("%s %s -> %s (%.2f ms)", request.method, request.url.path, response.status_code, duration_ms)
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again later."},
    )


@app.get("/health", tags=["System"])
@app.get("/api/health", tags=["System"])
@app.get("/api/v1/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    """Health check verifying database connectivity and ML model artifact availability."""
    db_status = "connected"
    http_code = status.HTTP_200_OK
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unreachable"
        http_code = status.HTTP_503_SERVICE_UNAVAILABLE

    ml_status = "ready" if DEFAULT_ARTIFACT_PATH.exists() else "unavailable"

    payload = {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "ml_model": ml_status,
    }
    return JSONResponse(status_code=http_code, content=payload)


# Mount API routes under /api and /api/v1 for frontend compatibility
app.include_router(api_router, prefix=settings.API_PREFIX)
app.include_router(api_router, prefix=settings.API_V1_STR)
