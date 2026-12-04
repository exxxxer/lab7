"""Учебное хранилище в памяти; в последнем этапе заменяется Redis."""
from uuid import uuid4
import logging

logger = logging.getLogger(__name__)


tasks_storage: dict[str, dict] = {}


async def create_task() -> str:
    task_id = str(uuid4())
    tasks_storage[task_id] = {"status": "pending", "result": None}
    logger.info("Created task %s", task_id)
    return task_id


async def update_task(task_id: str, status: str | None = None, result=None, fields: dict | None = None):
    if task_id in tasks_storage:
        if status is not None:
            tasks_storage[task_id]["status"] = status
            logger.info("Task %s status=%s", task_id, status)
        if result is not None:
            tasks_storage[task_id]["result"] = result
        if fields:
            tasks_storage[task_id].update(fields)


async def get_task(task_id: str):
    return tasks_storage.get(task_id)
