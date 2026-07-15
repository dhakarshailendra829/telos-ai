"""
Remediation / recovery simulation options for an incident.
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RemediationOption(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    incident_id: int = Field(foreign_key="incident.id")

    strategy: str                       # e.g. "Restart Pods", "Rollback Deployment"
    description: Optional[str] = None
    risk: RiskLevel = Field(default=RiskLevel.MEDIUM)
    estimated_recovery_minutes: float
    recommended: bool = Field(default=False)

    created_at: datetime = Field(default_factory=datetime.utcnow)

    incident: Optional["Incident"] = Relationship(back_populates="remediation_options")
