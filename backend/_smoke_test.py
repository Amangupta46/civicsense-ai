"""Quick smoke-test — verify all modules import cleanly."""
import sys
sys.path.insert(0, ".")

from app.config.settings import get_settings
from app.database.connection import Base, get_db
from app.models.issue_model import Issue, IssueSeverity, IssueStatus
from app.schemas.issue_schema import (
    IssueReportRequest, IssueStatusUpdate, IssueResponse,
    IssueReportResponse, IssueListResponse,
    MapIssuesResponse, MapIssuePoint,
    AIResultSchema, HealthResponse,
)
from app.utils.file_utils import save_upload, delete_file
from app.services.ai_service import get_model_status, _calculate_severity
from app.services.issue_service import create_issue, get_issue_by_id
from app.controllers.issue_controller import report_issue
from app.controllers.ai_controller import model_info
from app.routes import issues, ai
from app.routes import map as map_router
from app.main import app

print("✅  ALL IMPORTS SUCCESSFUL")
print()
print("Registered routes:")
for route in app.routes:
    methods = getattr(route, "methods", None)
    path = getattr(route, "path", "")
    if methods:
        print(f"  {list(methods)[0]:<8} {path}")

settings = get_settings()
print()
print(f"Settings OK — App: {settings.APP_NAME}  Upload dir: {settings.UPLOAD_DIR}")
print(f"AI mock mode: {get_model_status()}")
print()
print("✅  Smoke test PASSED")
