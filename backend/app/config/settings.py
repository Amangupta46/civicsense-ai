"""
CivicSense AI — Application Settings
All configuration is driven by environment variables (or a .env file).
"""
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────────────────
    APP_NAME: str = "CivicSense AI Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"

    # ── Server ───────────────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str = (
        "postgresql+asyncpg://civicsense:civicsense@localhost:5432/civicsense_db"
    )

    # ── File Upload ──────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 10                 # Max upload size in MB
    ALLOWED_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "webp"]
    IMAGE_QUALITY: int = 85                    # JPEG compression quality (1-95)
    IMAGE_MAX_WIDTH: int = 1280                # Max pixel width after resize

    # ── AI Model ─────────────────────────────────────────────────────────────
    MODEL_PATH: str = "models/civicsense_yolov8.pt"
    CONFIDENCE_THRESHOLD: float = 0.30        # Minimum confidence to accept
    SEVERITY_HIGH: float = 0.85               # confidence ≥ this → high
    SEVERITY_MEDIUM_LOW: float = 0.60         # confidence ≥ this → medium else low

    # ── CORS ─────────────────────────────────────────────────────────────────
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://*.vercel.app",
    ]

    # ── Rate Limiting ────────────────────────────────────────────────────────
    RATE_LIMIT_REPORT: str = "10/minute"      # POST /issues/report
    RATE_LIMIT_GLOBAL: str = "60/minute"      # all other routes

    # ── Pagination ───────────────────────────────────────────────────────────
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def upload_dir_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Cached singleton — import this everywhere."""
    return Settings()
