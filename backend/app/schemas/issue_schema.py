"""
CivicSense AI — Pydantic Schemas (request / response contracts).

Keeps the HTTP layer completely decoupled from the ORM model.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


# ── Shared ────────────────────────────────────────────────────────────────────
class OrmBase(BaseModel):
    model_config = {"from_attributes": True}


# ── Issue Report (POST /issues/report) ────────────────────────────────────────
class IssueReportRequest(BaseModel):
    """
    Validated as Form fields alongside the uploaded file.
    Note: the image itself arrives as an UploadFile — not part of this schema.
    """
    latitude: float = Field(..., ge=-90, le=90, description="GPS latitude")
    longitude: float = Field(..., ge=-180, le=180, description="GPS longitude")
    description: Optional[str] = Field(
        None, max_length=1000, description="Optional citizen description"
    )


# ── Status Update (PATCH /issues/{id}/status) ─────────────────────────────────
class IssueStatusUpdate(BaseModel):
    status: str = Field(
        ...,
        pattern="^(pending|in_progress|resolved)$",
        description="New workflow status",
    )


# ── Response Schemas ──────────────────────────────────────────────────────────
class AIResultSchema(BaseModel):
    """Embedded AI inference result block returned with the report response."""
    issue_type: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    severity: str
    model_version: str = "yolov8"


class IssueResponse(OrmBase):
    """Full issue object returned on create / read."""
    id: int
    image_url: str
    issue_type: str
    description: Optional[str]
    confidence: float
    severity: str
    latitude: float
    longitude: float
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None


class IssueReportResponse(BaseModel):
    """Response returned immediately after POST /issues/report."""
    issue_id: int
    issue_type: str
    severity: str
    confidence: float
    latitude: float
    longitude: float
    image_url: str
    status: str
    ai_result: AIResultSchema
    message: str = "Issue reported successfully"


class IssueListResponse(BaseModel):
    """Paginated list of issues."""
    total: int
    page: int
    page_size: int
    issues: List[IssueResponse]


# ── Map Response (GET /map/issues) ────────────────────────────────────────────
class MapIssuePoint(OrmBase):
    """Lightweight projection for map visualisation."""
    id: int
    lat: float = Field(alias="latitude")
    lng: float = Field(alias="longitude")
    type: str = Field(alias="issue_type")
    severity: str
    status: str


class MapIssuesResponse(BaseModel):
    total: int
    issues: List[MapIssuePoint]


# ── Health Check ──────────────────────────────────────────────────────────────
class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    ai_model: str
