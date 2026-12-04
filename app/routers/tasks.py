import asyncio
import logging
import time
from typing import Any
from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from app.storage import create_task, get_task
from app.queue import task_queue
from app.tasks import sync_cpu_bound

notify_router = APIRouter(prefix="/notify", tags=["notifications"])
router = APIRouter(prefix="/tasks", tags=["tasks"])
logger = logging.getLogger(__name__)
received_callbacks: list[dict] = []  # демонстрационный приёмник; не хранилище задач


def send_email(email: str, message: str) -> None:
    """Только имитация; письма реально не отправляются."""
    time.sleep(2)
    logger.info("Email sent to %s: %s [simulation]", email, message)


@notify_router.post("/email")
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}


class ProcessRequest(BaseModel):
    name: str = Field(..., min_length=1, examples=["test"])
    callback_url: HttpUrl | None = Field(default=None, description="URL из разрешённого списка CALLBACK_ALLOWED_URLS")


@router.post("/process")
async def start_processing(input_data: ProcessRequest):
    task_id = await create_task()
    await task_queue.put((task_id, input_data.model_dump(mode="json")))
    return {"task_id": task_id}


@router.post("/compute")
async def compute_sync(data: dict[str, Any]):
    return await asyncio.to_thread(sync_cpu_bound, data)


@router.post("/callback-receiver", tags=["callback-demo"])
async def receive_callback(payload: dict):
    received_callbacks.append(payload)
    logger.info("Received callback for task %s", payload.get("task_id"))
    return {"received": True}


@router.get("/received-callbacks", tags=["callback-demo"])
async def received():
    return received_callbacks[-20:]


@router.get("/{task_id}")
async def get_task_status(task_id: str):
    task = await get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
