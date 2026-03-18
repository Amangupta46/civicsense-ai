"""
CivicSense AI — Issue Service (Database Layer)

All database operations go through this service.
Controllers call the service; the service calls SQLAlchemy.
"""
import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.issue_model import Issue, IssueStatus
from app.schemas.issue_schema import IssueReportRequest

logger = logging.getLogger(__name__)


# ── Create ────────────────────────────────────────────────────────────────────
async def create_issue(
    db: AsyncSession,
    *,
    image_url: str,
    issue_type: str,
    confidence: float,
    severity: str,
    latitude: float,
    longitude: float,
    description: Optional[str] = None,
) -> Issue:
    """Persist a new civic issue and return the ORM object."""
    issue = Issue(
        image_url=image_url,
        issue_type=issue_type,
        confidence=confidence,
        severity=severity,
        latitude=latitude,
        longitude=longitude,
        description=description,
        status=IssueStatus.pending,
        created_at=datetime.now(timezone.utc),
    )
    db.add(issue)
    await db.flush()        # Get the auto-generated id without committing
    await db.refresh(issue)
    logger.info("Created issue id=%d  type=%s", issue.id, issue.issue_type)
    return issue


# ── Read: single ──────────────────────────────────────────────────────────────
async def get_issue_by_id(db: AsyncSession, issue_id: int) -> Issue:
    """Return a single issue or raise 404."""
    result = await db.execute(select(Issue).where(Issue.id == issue_id))
    issue = result.scalar_one_or_none()
    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Issue with id={issue_id} not found.",
        )
    return issue


# ── Read: paginated list ──────────────────────────────────────────────────────
async def list_issues(
    db: AsyncSession,
    *,
    page: int = 1,
    page_size: int = 20,
    issue_type: Optional[str] = None,
    severity: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> Tuple[List[Issue], int]:
    """
    Return (issues, total_count) with optional filters and pagination.
    """
    query = select(Issue).order_by(Issue.created_at.desc())
    count_query = select(func.count(Issue.id))

    # Optional filters
    if issue_type:
        query = query.where(Issue.issue_type == issue_type)
        count_query = count_query.where(Issue.issue_type == issue_type)

    if severity:
        query = query.where(Issue.severity == severity)
        count_query = count_query.where(Issue.severity == severity)

    if status_filter:
        query = query.where(Issue.status == status_filter)
        count_query = count_query.where(Issue.status == status_filter)

    # Count without LIMIT
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    issues = result.scalars().all()

    return list(issues), total


# ── Read: map projection ──────────────────────────────────────────────────────
async def get_map_issues(
    db: AsyncSession,
    *,
    issue_type: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Issue]:
    """Return issues for map visualisation (all coordinates, no pagination)."""
    query = select(Issue).order_by(Issue.created_at.desc())

    if issue_type:
        query = query.where(Issue.issue_type == issue_type)
    if status_filter:
        query = query.where(Issue.status == status_filter)

    result = await db.execute(query)
    return list(result.scalars().all())


# ── Update: status ────────────────────────────────────────────────────────────
async def update_issue_status(
    db: AsyncSession,
    issue_id: int,
    new_status: str,
) -> Issue:
    """Update the workflow status of an existing issue."""
    issue = await get_issue_by_id(db, issue_id)

    valid_statuses = {s.value for s in IssueStatus}
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status '{new_status}'. Valid: {valid_statuses}",
        )

    issue.status = IssueStatus(new_status)
    issue.updated_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(issue)
    logger.info("Updated issue id=%d  status→%s", issue.id, new_status)
    return issue


# ── Delete ────────────────────────────────────────────────────────────────────
async def delete_issue(db: AsyncSession, issue_id: int) -> None:
    """Hard-delete an issue (admin use only)."""
    issue = await get_issue_by_id(db, issue_id)
    await db.delete(issue)
    await db.flush()
    logger.info("Deleted issue id=%d", issue_id)


# ── Stats ─────────────────────────────────────────────────────────────────────
async def get_stats(db: AsyncSession) -> dict:
    """Return aggregate counts for the dashboard."""
    total_result = await db.execute(select(func.count(Issue.id)))
    total = total_result.scalar_one()

    pending_result = await db.execute(
        select(func.count(Issue.id)).where(Issue.status == IssueStatus.pending)
    )
    pending = pending_result.scalar_one()

    in_progress_result = await db.execute(
        select(func.count(Issue.id)).where(Issue.status == IssueStatus.in_progress)
    )
    in_progress = in_progress_result.scalar_one()

    resolved_result = await db.execute(
        select(func.count(Issue.id)).where(Issue.status == IssueStatus.resolved)
    )
    resolved = resolved_result.scalar_one()

    high_result = await db.execute(
        select(func.count(Issue.id)).where(Issue.severity == "high")
    )
    high = high_result.scalar_one()

    return {
        "total": total,
        "pending": pending,
        "in_progress": in_progress,
        "resolved": resolved,
        "high_severity": high,
    }
