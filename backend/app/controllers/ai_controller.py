"""
CivicSense AI — AI Controller

Exposes diagnostic / metadata endpoints for the AI inference pipeline.
"""
import logging

from app.services.ai_service import get_model_status

logger = logging.getLogger(__name__)


async def model_info() -> dict:
    """Return current AI model status for the health / debug endpoint."""
    status = get_model_status()
    return {
        "model": "yolov8",
        "status": status,
        "framework": "ultralytics",
        "inference_mode": "async (thread-pool)",
    }
