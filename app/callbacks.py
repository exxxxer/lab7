"""Callback POST: повторные попытки, журналирование и список разрешённых URL."""
import asyncio
import logging
import httpx
from app.config import settings
from app.storage import update_task

logger = logging.getLogger(__name__)


async def deliver_callback(task_id: str, callback_url: str, result: dict):
    allowed = {url.strip() for url in settings.callback_allowed_urls.split(",") if url.strip()}
    if callback_url not in allowed:
        logger.warning("Callback blocked for task %s: URL is not allowlisted", task_id)
        await update_task(task_id, fields={"callback_status": "blocked"})
        return

    async with httpx.AsyncClient(timeout=3.0, follow_redirects=False, trust_env=False) as client:
        for attempt in range(1, 4):
            try:
                resp = await client.post(callback_url, json={"task_id": task_id, "result": result})
                resp.raise_for_status()
                logger.info("Callback delivered for task %s on attempt %s", task_id, attempt)
                await update_task(task_id, fields={"callback_status": "delivered"})
                return
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                logger.warning("Callback attempt %d/3 for %s failed: %s", attempt, task_id, exc)
                if attempt < 3:
                    await asyncio.sleep(0.5 * (2 ** (attempt - 1)))
    await update_task(task_id, fields={"callback_status": "failed"})
