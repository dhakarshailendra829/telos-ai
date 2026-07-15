from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.core.database import get_session
from app.services import simulation as simulation_service

router = APIRouter(prefix="/incidents", tags=["simulation"])


@router.get("/{incident_id}/options")
async def get_options(incident_id: int, session: AsyncSession = Depends(get_session)):
    options = await simulation_service.list_options(session, incident_id)
    return [o.model_dump() for o in options]


@router.post("/{incident_id}/options/{option_id}/select")
async def select_option(incident_id: int, option_id: int, session: AsyncSession = Depends(get_session)):
    option = await simulation_service.select_remediation(session, option_id)
    if option is None:
        raise HTTPException(status_code=404, detail="Remediation option not found")
    return option.model_dump()
