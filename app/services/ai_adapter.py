import httpx
from app.config import settings

async def send_to_ai(payload: dict) -> dict | None:
    if not settings.AI_SERVICE_URL:
        return None
    headers = {"Authorization": f"Bearer {settings.AI_SERVICE_TOKEN}"} if settings.AI_SERVICE_TOKEN else {}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(settings.AI_SERVICE_URL, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()
