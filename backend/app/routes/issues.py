"""
CivicSense AI — /issues Router

Endpoints:
  POST   /issues/report           – upload + AI detect + persist
  GET    /issues                  – paginated list (with optional filters)
  GET    /issues/stats            – aggregate counts (dashboard widgets)
  GET    /issues/{id}             – single issue
  PATCH  /issues/{id}/status      – authority status update
"""
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import issue_controller
from app.database.connection import get_db
from app.schemas.issue_schema import (
    AIResultSchema,
    IssueListResponse,
    IssueReportResponse,
    IssueResponse,
    IssueStatusUpdate,
)
from app.config.settings import get_settings

router = APIRouter(prefix="/issues", tags=["Issues"])
settings = get_settings()


# ── POST /issues/report ───────────────────────────────────────────────────────
@router.post(
    "/report",
    response_model=IssueReportResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Report a civic issue (multipart upload + AI detection)",
)
async def report_issue(
    image: UploadFile = File(..., description="Image of the civic problem (JPG/PNG/WEBP)"),
    latitude: float = Form(..., ge=-90, le=90, description="GPS latitude"),
    longitude: float = Form(..., ge=-180, le=180, description="GPS longitude"),
    description: Optional[str] = Form(
        None, max_length=1000, description="Optional citizen description"
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Full pipeline:
    1. Validate & compress image
    2. Run YOLOv8 inference (thread-pool, non-blocking)
    3. Derive severity from confidence
    4. Persist to PostgreSQL
    5. Return structured JSON response
    """
    issue = await issue_controller.report_issue(
        db,
        image=image,
        latitude=latitude,
        longitude=longitude,
        description=description,
    )

    ai: dict = issue._ai_result  # type: ignore[attr-defined]

    return IssueReportResponse(
        issue_id=issue.id,
        issue_type=issue.issue_type,
        severity=issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
        confidence=issue.confidence,
        latitude=issue.latitude,
        longitude=issue.longitude,
        image_url=issue.image_url,
        status=issue.status.value if hasattr(issue.status, "value") else issue.status,
        ai_result=AIResultSchema(
            issue_type=ai["issue_type"],
            confidence=ai["confidence"],
            severity=ai["severity"],
        ),
        message="Issue reported successfully",
    )


# ── GET /issues/stats ─────────────────────────────────────────────────────────
@router.get(
    "/stats",
    summary="Dashboard aggregate statistics",
)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns total, pending, in-progress, resolved, and high-severity counts.
    Used by the Next.js dashboard widgets.
    """
    return await issue_controller.get_dashboard_stats(db)


# ── GET /issues ───────────────────────────────────────────────────────────────
@router.get(
    "",
    response_model=IssueListResponse,
    summary="List all issues (paginated, filterable)",
)
async def list_issues(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(
        settings.DEFAULT_PAGE_SIZE,
        ge=1,
        le=settings.MAX_PAGE_SIZE,
        description="Results per page",
    ),
    issue_type: Optional[str] = Query(None, description="Filter by issue type"),
    severity: Optional[str] = Query(
        None, pattern="^(high|medium|low)$", description="Filter by severity"
    ),
    status_filter: Optional[str] = Query(
        None,
        alias="status",
        pattern="^(pending|in_progress|resolved)$",
        description="Filter by workflow status",
    ),
    db: AsyncSession = Depends(get_db),
):
    issues, total = await issue_controller.fetch_issues(
        db,
        page=page,
        page_size=page_size,
        issue_type=issue_type,
        severity=severity,
        status_filter=status_filter,
    )

    def _to_schema(issue) -> IssueResponse:
        return IssueResponse(
            id=issue.id,
            image_url=issue.image_url,
            issue_type=issue.issue_type,
            description=issue.description,
            confidence=issue.confidence,
            severity=issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
            latitude=issue.latitude,
            longitude=issue.longitude,
            status=issue.status.value if hasattr(issue.status, "value") else issue.status,
            created_at=issue.created_at,
            updated_at=issue.updated_at,
        )

    return IssueListResponse(
        total=total,
        page=page,
        page_size=page_size,
        issues=[_to_schema(i) for i in issues],
    )


# ── GET /issues/{id} ──────────────────────────────────────────────────────────
@router.get(
    "/{issue_id}",
    response_model=IssueResponse,
    summary="Get a single issue by ID",
)
async def get_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db),
):
    issue = await issue_controller.fetch_issue(db, issue_id)
    return IssueResponse(
        id=issue.id,
        image_url=issue.image_url,
        issue_type=issue.issue_type,
        description=issue.description,
        confidence=issue.confidence,
        severity=issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
        latitude=issue.latitude,
        longitude=issue.longitude,
        status=issue.status.value if hasattr(issue.status, "value") else issue.status,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
    )


# ── PATCH /issues/{id}/status ─────────────────────────────────────────────────
@router.patch(
    "/{issue_id}/status",
    response_model=IssueResponse,
    summary="Update the workflow status of an issue (authority action)",
)
async def update_status(
    issue_id: int,
    payload: IssueStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    issue = await issue_controller.change_status(db, issue_id, payload.status)
    return IssueResponse(
        id=issue.id,
        image_url=issue.image_url,
        issue_type=issue.issue_type,
        description=issue.description,
        confidence=issue.confidence,
        severity=issue.severity.value if hasattr(issue.severity, "value") else issue.severity,
        latitude=issue.latitude,
        longitude=issue.longitude,
        status=issue.status.value if hasattr(issue.status, "value") else issue.status,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
    )
