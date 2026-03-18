"""
CivicSense AI — /map Router

Endpoints:
  GET /map/issues   – lightweight coordinate list for map visualisation
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import issue_controller
from app.database.connection import get_db
from app.schemas.issue_schema import MapIssuePoint, MapIssuesResponse

router = APIRouter(prefix="/map", tags=["Map"])


@router.get(
    "/issues",
    response_model=MapIssuesResponse,
    summary="Get all issue coordinates for map visualisation",
)
async def get_map_issues(
    issue_type: Optional[str] = Query(
        None, description="Filter pins by civic issue type"
    ),
    status_filter: Optional[str] = Query(
        None,
        alias="status",
        pattern="^(pending|in_progress|resolved)$",
        description="Filter pins by workflow status",
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns a lightweight list of issue coordinates suitable for
    rendering map markers in the Next.js frontend.

    Example response:
    ```json
    {
      "total": 2,
      "issues": [
        {"id": 1, "lat": 25.4358, "lng": 81.8463, "type": "garbage",
         "severity": "high", "status": "pending"},
        ...
      ]
    }
    ```
    """
    issues = await issue_controller.fetch_map_issues(
        db,
        issue_type=issue_type,
        status_filter=status_filter,
    )

    points = [
        MapIssuePoint.model_validate(
            {
                "id": i.id,
                "latitude": i.latitude,
                "longitude": i.longitude,
                "issue_type": i.issue_type,
                "severity": i.severity.value if hasattr(i.severity, "value") else i.severity,
                "status": i.status.value if hasattr(i.status, "value") else i.status,
            }
        )
        for i in issues
    ]

    return MapIssuesResponse(total=len(points), issues=points)
