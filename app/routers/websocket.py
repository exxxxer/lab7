import asyncio
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.storage import get_task

router = APIRouter(tags=["WebSocket"])
logger = logging.getLogger(__name__)


@router.websocket("/ws/task/{task_id}")
async def websocket_task_status(websocket: WebSocket, task_id: str):
    await websocket.accept()
    logger.info("WebSocket connected for task %s", task_id)
    try:
        while True:
            task = await get_task(task_id)
            if task is None:
                await websocket.send_json({"error": "Task not found"})
                break
            await websocket.send_json(task)
            if task["status"] in ("completed", "error"):
                break
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected: %s", task_id)
    finally:
        try:
            await websocket.close()
        except RuntimeError:
            pass
