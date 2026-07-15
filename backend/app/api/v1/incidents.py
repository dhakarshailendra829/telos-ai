import json
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.core.database import get_session
from app.schemas.incident import IncidentOut, FeedbackIn, AlertIn
from app.services import ingestion, feedback as feedback_service, simulation as simulation_service

router = APIRouter(prefix="/incidents", tags=["incidents"])


async def _serialize(incident, session: AsyncSession) -> dict:
    data = incident.model_dump()
    data["affected_services"] = json.loads(incident.affected_services or "[]")
    data["evidence"] = json.loads(incident.evidence or "[]")

    options = await simulation_service.list_options(session, incident.id)
    data["remediation_options"] = [opt.model_dump() for opt in options]
    return data


@router.get("", response_model=list[IncidentOut])
async def get_incidents(status: str | None = None, session: AsyncSession = Depends(get_session)):
    incidents = await ingestion.list_incidents(session, status=status)
    return [await _serialize(i, session) for i in incidents]


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(incident_id: int, session: AsyncSession = Depends(get_session)):
    incident = await ingestion.get_incident(session, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return await _serialize(incident, session)


@router.post("/ingest", response_model=IncidentOut, status_code=201)
async def ingest_alerts(alerts: list[AlertIn], session: AsyncSession = Depends(get_session)):
    if not alerts:
        raise HTTPException(status_code=400, detail="At least one alert is required")
    incident = await ingestion.ingest_alerts(session, [a.model_dump() for a in alerts])
    return await _serialize(incident, session)


@router.post("/{incident_id}/feedback", status_code=201)
async def post_feedback(
    incident_id: int, payload: FeedbackIn, session: AsyncSession = Depends(get_session)
):
    incident = await ingestion.get_incident(session, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    result = await feedback_service.submit_feedback(session, incident_id, payload.model_dump())
    return {"id": result.id, "status": "recorded"}