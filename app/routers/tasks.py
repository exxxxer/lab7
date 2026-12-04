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
