"""
CivicSense AI — SQLAlchemy ORM Model for the `issues` table.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    Enum as SAEnum,
)
import enum

from app.database.connection import Base


# ── Enums ─────────────────────────────────────────────────────────────────────
class IssueSeverity(str, enum.Enum):
    high = "high"
    medium = "medium"
    low = "low"


class IssueStatus(str, enum.Enum):
    pending = "pending"
    in_progress = "in_progress"
    resolved = "resolved"


# ── ORM Model ─────────────────────────────────────────────────────────────────
class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # The stored filename / relative URL to the uploaded image
    image_url = Column(String(512), nullable=False)

    # AI-detected category (e.g. "garbage", "pothole", "waterlogging")
    issue_type = Column(String(100), nullable=False, index=True)

    # Free-text description supplied by the citizen
    description = Column(Text, nullable=True)

    # AI confidence score [0.0 – 1.0] returned by the model
    confidence = Column(Float, nullable=False, default=0.0)

    # Derived from confidence
    severity = Column(
        SAEnum(IssueSeverity, name="issueseverity"),
        nullable=False,
        default=IssueSeverity.low,
        index=True,
    )

    # Geographic coordinates
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    # Workflow status
    status = Column(
        SAEnum(IssueStatus, name="issuestatus"),
        nullable=False,
        default=IssueStatus.pending,
        index=True,
    )

    # Metadata
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=True,
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self) -> str:
        return f"<Issue id={self.id} type={self.issue_type} severity={self.severity}>"
