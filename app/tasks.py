import asyncio
from app.config import settings
from app.storage import update_task
from app.callbacks import deliver_callback


async def long_running_task(task_id: str, input_data: dict):
    """Имитирует длительную обработку без блокировки event loop."""
    try:
        await update_task(task_id, "running", {"progress": 0, "total": settings.task_steps})
        for step in range(1, settings.task_steps + 1):
            await asyncio.sleep(settings.task_step_delay)
            await update_task(task_id, "running", {"progress": step, "total": settings.task_steps})
        result = {"output": f"Processed {input_data.get('name', 'unknown')}"}
        await update_task(task_id, "completed", result)
        if input_data.get("callback_url"):
            await deliver_callback(task_id, str(input_data["callback_url"]), result)
    except Exception as exc:
        await update_task(task_id, "error", {"error": str(exc)})


def sync_cpu_bound(data: dict) -> dict:
    import time
    time.sleep(3)
    return {"computed": data.get("value", 0) * 2}
