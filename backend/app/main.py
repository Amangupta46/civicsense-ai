"""
CivicSense AI — FastAPI Application Entry Point

Startup sequence:
  1. Load settings (pydantic-settings / .env)
  2. Create database tables (if they don't exist)
  3. Mount static file directory for serving uploaded images
  4. Register CORS middleware
  5. Register rate-limit middleware (SlowAPI)
  6. Register centralized exception handlers
  7. Include all routers
  8. Expose /health endpoint
"""
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.config.settings import get_settings
from app.database.connection import create_tables
from app.routes import ai, issues, map as map_router

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("civicsense")

settings = get_settings()


# ── Rate Limiter ──────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT_GLOBAL])


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run once on startup; clean up on shutdown."""
    logger.info("🚀  Starting CivicSense AI Backend v%s", settings.APP_VERSION)

    # Ensure upload directory exists
    settings.upload_dir_path.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir_path / "issues").mkdir(exist_ok=True)
    (settings.upload_dir_path / "tmp").mkdir(exist_ok=True)

    # Create database tables
    try:
        await create_tables()
        logger.info("✅  Database tables ready")
    except Exception as exc:
        logger.error("❌  Could not connect to database: %s", exc)
        # Don't crash — let individual requests fail gracefully

    yield

    logger.info("🛑  Shutting down CivicSense AI Backend")


# ── App Instance ──────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Production-ready FastAPI backend for the CivicSense AI civic-issue "
        "reporting platform.  Accepts image uploads, runs YOLOv8 detection, "
        "stores results in PostgreSQL, and exposes REST APIs for the Next.js frontend."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# ── Middleware: Rate Limiting ─────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


# ── Middleware: CORS ──────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# ── Middleware: Request Timing ─────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = float(f"{(time.perf_counter() - start) * 1000:.2f}")
    response.headers["X-Process-Time-Ms"] = str(elapsed)
    return response


# ── Static Files (uploaded images) ───────────────────────────────────────────
uploads_path = Path(settings.UPLOAD_DIR)
uploads_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")


# ── Centralized Exception Handlers ────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return 422 with a clean, frontend-friendly error structure."""
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "field": " → ".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            }
        )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": "Validation failed", "errors": errors},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all handler — never leak stack traces in production."""
    logger.error("Unhandled exception on %s %s: %s", request.method, request.url, exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An unexpected error occurred. Please try again.",
        },
    )


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(issues.router)
app.include_router(map_router.router)
app.include_router(ai.router)


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], summary="Service health check")
async def health_check():
    """
    Lightweight liveness probe.
    Returns 200 when the server is running.
    Used by Docker HEALTHCHECK and Render/Railway health monitors.
    """
    from app.services.ai_service import get_model_status

    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "ai_model": get_model_status(),
    }


# ── Root ──────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"], include_in_schema=False)
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }
