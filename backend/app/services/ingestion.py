import json
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.models.incident import Incident, Alert, Severity, IncidentStatus
from app.agents.orchestrator import run_incident_workflow


async def ingest_alerts(session: AsyncSession, alerts_in: list[dict]) -> Incident:
    result = run_incident_workflow(alerts_in)

    incident = Incident(
        title=result.get("title", "Untitled Incident"),
        root_cause=result.get("root_cause"),
        confidence=result.get("confidence"),
        severity=Severity(result.get("severity", "medium")),
        status=IncidentStatus.INVESTIGATING,
        affected_users=result.get("affected_users"),
        affected_services=json.dumps(result.get("affected_services", [])),
        estimated_revenue_at_risk=result.get("estimated_revenue_at_risk"),
        evidence=json.dumps(result.get("evidence", [])),
        postmortem=result.get("postmortem"),
    )
    session.add(incident)
    await session.flush()

    for a in alerts_in:
        session.add(Alert(
            source=a.get("source", "unknown"),
            service=a.get("service", "unknown"),
            message=a.get("message", ""),
            raw_payload=json.dumps(a.get("raw_payload", {})),
            severity=Severity(a.get("severity", "medium")),
            incident_id=incident.id,
        ))

    from app.models.simulation import RemediationOption, RiskLevel
    for opt in result.get("remediation_options", []):
        session.add(RemediationOption(
            incident_id=incident.id,
            strategy=opt.get("strategy", "Unknown"),
            description=opt.get("description"),
            risk=RiskLevel(opt.get("risk", "medium")),
            estimated_recovery_minutes=opt.get("estimated_recovery_minutes", 0.0),
            recommended=opt.get("recommended", False),
        ))

    await session.commit()
    await session.refresh(incident)
    return incident


async def get_incident(session: AsyncSession, incident_id: int) -> Incident | None:
    return await session.get(Incident, incident_id)


async def list_incidents(session: AsyncSession, status: str | None = None) -> list[Incident]:
    query = select(Incident).order_by(Incident.created_at.desc())
    if status:
        query = query.where(Incident.status == status)
    result = await session.execute(query)
    return result.scalars().all()
