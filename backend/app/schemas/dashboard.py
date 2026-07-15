"""
Schemas for the business-impact / SRE dashboard summary endpoint.
"""
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    open_incidents: int
    critical_incidents: int
    total_affected_users: int
    avg_mttr_minutes: float
    incidents_last_24h: int
