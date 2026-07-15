from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.models.simulation import RemediationOption


async def list_options(session: AsyncSession, incident_id: int) -> list[RemediationOption]:
    query = select(RemediationOption).where(RemediationOption.incident_id == incident_id)
    result = await session.execute(query)
    return result.scalars().all()


async def select_remediation(session: AsyncSession, option_id: int) -> RemediationOption | None:
    option = await session.get(RemediationOption, option_id)
    if option is None:
        return None
    option.recommended = True
    session.add(option)
    await session.commit()
    await session.refresh(option)
    return option
