from datetime import datetime
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models.feedback import Feedback
from app.models.incident import Incident, IncidentStatus
from app.agents.learner_agent import run_learner


async def submit_feedback(session: AsyncSession, incident_id: int, payload: dict) -> Feedback:
    feedback = Feedback(incident_id=incident_id, **payload)
    session.add(feedback)

    incident = await session.get(Incident, incident_id)
    if incident is not None:
        incident.status = IncidentStatus.RESOLVED
        incident.resolved_at = datetime.utcnow()
        if not payload.get("was_diagnosis_correct") and payload.get("corrected_root_cause"):
            incident.root_cause = payload["corrected_root_cause"]
        session.add(incident)

        run_learner(
            {
                "incident_id": incident.id,
                "title": incident.title,
                "root_cause": incident.root_cause,
                "affected_services": [],
                "remediation_options": [],
            },
            feedback=payload,
        )

    await session.commit()
    await session.refresh(feedback)
    return feedback
