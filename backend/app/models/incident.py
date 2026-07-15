"""
Core incident + alert data models.
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    SIMULATING = "simulating"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Alert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source: str = Field(index=True)          # e.g. "Prometheus", "Zabbix"
    service: str = Field(index=True)         # e.g. "payment-api"
    message: str
    raw_payload: str = Field(default="{}")   # JSON string of the original alert
    severity: Severity = Field(default=Severity.MEDIUM)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    incident_id: Optional[int] = Field(default=None, foreign_key="incident.id")
    incident: Optional["Incident"] = Relationship(back_populates="alerts")


class Incident(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    summary: Optional[str] = None
    root_cause: Optional[str] = None
    confidence: Optional[float] = None          # 0.0 - 1.0, from Root-Cause Agent
    severity: Severity = Field(default=Severity.MEDIUM)
    status: IncidentStatus = Field(default=IncidentStatus.OPEN)

    affected_users: Optional[int] = None        # from Impact Agent
    affected_services: str = Field(default="[]")  # JSON list
    estimated_revenue_at_risk: Optional[float] = None

    evidence: str = Field(default="[]")          # JSON list of {source, snippet}
    postmortem: Optional[str] = None             # Markdown, from Reporter Agent

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None

    alerts: list[Alert] = Relationship(back_populates="incident")
    remediation_options: list["RemediationOption"] = Relationship(back_populates="incident")
    feedback_entries: list["Feedback"] = Relationship(back_populates="incident")
