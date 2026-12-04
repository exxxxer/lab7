import time
from fastapi import APIRouter, BackgroundTasks

notify_router = APIRouter(prefix="/notify", tags=["notifications"])
router = APIRouter(prefix="/tasks", tags=["tasks"])


def send_email(email: str, message: str) -> None:
    """Учебная имитация отправки письма: реальный SMTP не используется."""
    time.sleep(2)
    print(f"Email sent to {email}: {message}", flush=True)


@notify_router.post("/email")
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}

from fastapi import HTTPException
from app.storage import create_task, get_task
from app.tasks import long_running_task


@router.post("/process")
async def start_processing(input_data: dict, background_tasks: BackgroundTasks):
    task_id = await create_task()
    from app.queue import task_queue
    await task_queue.put((task_id, input_data))
    return {"task_id": task_id}


@router.get("/{task_id}")
async def get_task_status(task_id: str):
    task = await get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

from app.tasks import sync_cpu_bound
import asyncio


@router.post("/compute")
async def compute_sync(data: dict):
    result = await asyncio.to_thread(sync_cpu_bound, data)
    return result
