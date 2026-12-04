"""Учебное хранилище в памяти; в последнем этапе заменяется Redis."""
from uuid import uuid4


tasks_storage: dict[str, dict] = {}


async def create_task() -> str:
    task_id = str(uuid4())
    tasks_storage[task_id] = {"status": "pending", "result": None}
    return task_id


async def update_task(task_id: str, status: str, result=None):
    if task_id in tasks_storage:
        tasks_storage[task_id]["status"] = status
        if result is not None:
            tasks_storage[task_id]["result"] = result


async def get_task(task_id: str):
    return tasks_storage.get(task_id)
