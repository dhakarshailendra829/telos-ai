"""
Shared LangGraph state object passed between all agent nodes in the incident workflow.
"""
from typing import TypedDict, Optional


class IncidentState(TypedDict, total=False):
    incident_id: int
    alerts: list[dict]                 # raw alerts being correlated
    correlated: bool
    title: str

    root_cause: Optional[str]
    confidence: Optional[float]
    evidence: list[dict]               # [{source, snippet, relevance}]

    affected_users: Optional[int]
    affected_services: list[str]
    estimated_revenue_at_risk: Optional[float]
    severity: str

    remediation_options: list[dict]    # [{strategy, risk, estimated_recovery_minutes, ...}]

    graph_cascade: list[str]           # services impacted downstream

    postmortem: Optional[str]

    feedback: Optional[dict]
    errors: list[str]
