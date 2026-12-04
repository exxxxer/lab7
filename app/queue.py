"""Один последовательный воркер для asyncio.Queue."""
import asyncio
import logging
from app.tasks import long_running_task

logger = logging.getLogger(__name__)
task_queue: asyncio.Queue[tuple[str, dict]] = asyncio.Queue()


async def worker_loop():
    while True:
        task_id, data = await task_queue.get()
        try:
            logger.info("Queue worker START %s", task_id)
            await long_running_task(task_id, data)
            logger.info("Queue worker END %s", task_id)
        except Exception:
            logger.exception("Queue worker FAILED %s", task_id)
        finally:
            task_queue.task_done()
