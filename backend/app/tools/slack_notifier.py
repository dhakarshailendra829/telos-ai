import httpx
from app.core.config import settings
from app.core.logging import log


async def notify_slack(text: str) -> None:
    if not settings.SLACK_WEBHOOK_URL:
        log.warning("SLACK_WEBHOOK_URL not configured; skipping notification")
        return
    async with httpx.AsyncClient() as client:
        response = await client.post(settings.SLACK_WEBHOOK_URL, json={"text": text})
        response.raise_for_status()
