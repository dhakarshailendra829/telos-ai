"""
Pydantic request/response schemas for the Incident API.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.incident import Severity, IncidentStatus


class AlertIn(BaseModel):
    source: str
    service: str
    message: str
    raw_payload: dict = {}
    severity: Severity = Severity.MEDIUM


class AlertOut(AlertIn):
    id: int
    created_at: datetime


class EvidenceItem(BaseModel):
    source: str          # e.g. "logs", "metrics", "runbook:redis-failover.md"
    snippet: str
    relevance: Optional[float] = None


class RemediationOptionOut(BaseModel):
    id: int
    strategy: str
    description: Optional[str] = None
    risk: str
    estimated_recovery_minutes: float
    recommended: bool


class IncidentOut(BaseModel):
    id: int
    title: str
    summary: Optional[str] = None
    root_cause: Optional[str] = None
    confidence: Optional[float] = None
    severity: Severity
    status: IncidentStatus
    affected_users: Optional[int] = None
    affected_services: list[str] = []
    estimated_revenue_at_risk: Optional[float] = None
    evidence: list[EvidenceItem] = []
    postmortem: Optional[str] = None
    remediation_options: list[RemediationOptionOut] = []
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None


class IncidentCreate(BaseModel):
    """Manual incident creation; usually incidents are auto-created by the Correlator Agent."""
    title: str
    alerts: list[AlertIn] = []


class FeedbackIn(BaseModel):
    was_diagnosis_correct: bool
    corrected_root_cause: Optional[str] = None
    chosen_remediation_id: Optional[int] = None
    comment: Optional[str] = None
