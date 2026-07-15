from fastapi import APIRouter, Depends
from sqlmodel import select, func
from sqlmodel.ext.asyncio.session import AsyncSession
from datetime import datetime, timedelta
from app.core.database import get_session
from app.models.incident import Incident, IncidentStatus, Severity
from app.schemas.dashboard import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_summary(session: AsyncSession = Depends(get_session)):
    open_count = await session.execute(
        select(func.count()).select_from(Incident).where(Incident.status != IncidentStatus.CLOSED)
    )
    critical_count = await session.execute(
        select(func.count()).select_from(Incident).where(Incident.severity == Severity.CRITICAL)
    )
    users_sum = await session.execute(select(func.sum(Incident.affected_users)))
    since = datetime.utcnow() - timedelta(hours=24)
    last_24h = await session.execute(
        select(func.count()).select_from(Incident).where(Incident.created_at >= since)
    )

    resolved = await session.execute(
        select(Incident.created_at, Incident.resolved_at).where(Incident.resolved_at.is_not(None))
    )
    rows = resolved.all()
    if rows:
        avg_minutes = sum((r.resolved_at - r.created_at).total_seconds() / 60 for r in rows) / len(rows)
    else:
        avg_minutes = 0.0

    return DashboardSummary(
        open_incidents=open_count.scalar() or 0,
        critical_incidents=critical_count.scalar() or 0,
        total_affected_users=users_sum.scalar() or 0,
        avg_mttr_minutes=round(avg_minutes, 1),
        incidents_last_24h=last_24h.scalar() or 0,
    )
