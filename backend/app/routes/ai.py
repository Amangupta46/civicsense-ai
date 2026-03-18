"""
CivicSense AI — /ai Router

Endpoints:
  GET  /ai/status       – model load status
  POST /ai/analyze      – upload image, run YOLO, return JSON (no DB write)
  POST /ai/test         – alias of /ai/analyze (legacy name kept for compat)
"""
from fastapi import APIRouter, File, UploadFile, status
from fastapi.responses import JSONResponse

from app.controllers.ai_controller import model_info
from app.services.ai_service import run_inference
from app.utils.file_utils import save_upload, delete_file

router = APIRouter(prefix="/ai", tags=["AI"])


# ── GET /ai/status ────────────────────────────────────────────────────────────
@router.get(
    "/status",
    summary="AI model load status",
)
async def ai_status():
    """Returns whether the YOLOv8 model is loaded or running in mock mode."""
    return await model_info()


# ── POST /ai/analyze ──────────────────────────────────────────────────────────
@router.post(
    "/analyze",
    summary="Analyze an image with YOLOv8 (no database persistence)",
    status_code=status.HTTP_200_OK,
)
async def analyze_image(
    image: UploadFile = File(..., description="Civic issue image to analyse"),
):
    """
    Upload an image → run YOLOv8 detection → return structured JSON.

    The image is **deleted** immediately after inference — nothing is stored
    in the database.  Use `POST /issues/report` to persist a detected issue.

    Response example:
    ```json
    {
      "issue_type":  "pothole",
      "severity":    "medium",
      "confidence":  0.74,
      "raw_label":   "pothole",
      "bbox":        [120, 85, 430, 310],
      "num_detections": 3,
      "mock":        false
    }
    ```
    """
    image_path = await save_upload(image, subdir="tmp")
    try:
        result = await run_inference(image_path)
    finally:
        delete_file(image_path)

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "issue_type":      result["issue_type"],
            "severity":        result["severity"],
            "confidence":      result["confidence"],
            "raw_label":       result.get("raw_label", result["issue_type"]),
            "bbox":            result.get("bbox"),
            "num_detections":  result.get("num_detections", 1),
            "mock":            result.get("mock", False),
        },
    )


# ── POST /ai/test (alias) ─────────────────────────────────────────────────────
@router.post(
    "/test",
    summary="Alias of /ai/analyze — run inference without persisting",
    status_code=status.HTTP_200_OK,
    include_in_schema=False,      # hide from docs to avoid confusion
)
async def test_inference(
    image: UploadFile = File(..., description="Image to analyse"),
):
    """Legacy alias kept for backwards compatibility."""
    return await analyze_image(image)
