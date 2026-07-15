import httpx
from app.core.config import settings


async def query_prometheus(promql: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.PROMETHEUS_URL}/api/v1/query", params={"query": promql}
        )
        response.raise_for_status()
        return response.json()
