"""
CivicSense AI — Issue Controller

Orchestrates:
  1. File upload (file_utils)
  2. AI inference (ai_service)
  3. Database persistence (issue_service)

Controllers contain the business logic that ties services together.
They do NOT import FastAPI Request/Response directly — that stays in routes.
"""
import logging
from typing import List, Optional, Tuple

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.issue_model import Issue
from app.services import ai_service, issue_service
from app.utils.file_utils import delete_file, save_upload

logger = logging.getLogger(__name__)


# ── Report a new civic issue ──────────────────────────────────────────────────
async def report_issue(
    db: AsyncSession,
    *,
    image: UploadFile,
    latitude: float,
    longitude: float,
    description: Optional[str] = None,
) -> Issue:
    """
    Full pipeline:
      upload → compress → ai inference → db persist

    Cleans up the uploaded file if any step after the upload fails.
    """
    # Step 1 ── Save and compress image
    try:
        image_url = await save_upload(image, subdir="issues")
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Unexpected error saving upload: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process uploaded image.",
        )

    # Step 2 ── AI inference
    try:
        ai_result = await ai_service.run_inference(image_url)
    except Exception as exc:
        logger.error("AI inference failed: %s", exc, exc_info=True)
        delete_file(image_url)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI inference pipeline failed. Please try again.",
        )

    # Step 3 ── Persist to DB
    try:
        issue = await issue_service.create_issue(
            db,
            image_url=image_url,
            issue_type=ai_result["issue_type"],
            confidence=ai_result["confidence"],
            severity=ai_result["severity"],
            latitude=latitude,
            longitude=longitude,
            description=description,
        )
    except Exception as exc:
        logger.error("Database write failed: %s", exc, exc_info=True)
        delete_file(image_url)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save issue to database.",
        )

    # Attach the raw AI result so the route can build the full response
    issue._ai_result = ai_result  # type: ignore[attr-defined]
    return issue


# ── Fetch single issue ────────────────────────────────────────────────────────
async def fetch_issue(db: AsyncSession, issue_id: int) -> Issue:
    return await issue_service.get_issue_by_id(db, issue_id)


# ── Paginated list ────────────────────────────────────────────────────────────
async def fetch_issues(
    db: AsyncSession,
    *,
    page: int,
    page_size: int,
    issue_type: Optional[str],
    severity: Optional[str],
    status_filter: Optional[str],
) -> Tuple[List[Issue], int]:
    return await issue_service.list_issues(
        db,
        page=page,
        page_size=page_size,
        issue_type=issue_type,
        severity=severity,
        status_filter=status_filter,
    )


# ── Map data ──────────────────────────────────────────────────────────────────
async def fetch_map_issues(
    db: AsyncSession,
    *,
    issue_type: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Issue]:
    return await issue_service.get_map_issues(
        db, issue_type=issue_type, status_filter=status_filter
    )


# ── Status update ─────────────────────────────────────────────────────────────
async def change_status(
    db: AsyncSession,
    issue_id: int,
    new_status: str,
) -> Issue:
    return await issue_service.update_issue_status(db, issue_id, new_status)


# ── Stats ─────────────────────────────────────────────────────────────────────
async def get_dashboard_stats(db: AsyncSession) -> dict:
    return await issue_service.get_stats(db)
