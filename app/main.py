import asyncio
from contextlib import asynccontextmanager, suppress
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.demo_page import HTML
from app.config import settings
from app.logging_setup import setup_logging
from app.storage import configure_storage, close_storage
from app.queue import worker_loop
from app.routers import tasks, websocket


setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await configure_storage()
    worker = asyncio.create_task(worker_loop(), name="single-task-worker")
    try:
        yield
    finally:
        worker.cancel()
        with suppress(asyncio.CancelledError):
            await worker
        await close_storage()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(tasks.router)
app.include_router(tasks.notify_router)
app.include_router(websocket.router)


@app.get("/", tags=["general"])
async def root():
    return {"message": "Hello, Async FastAPI!"}


@app.get("/health", tags=["general"])
async def health():
    return {"status": "ok", "storage_backend": settings.storage_backend}


@app.get("/demo", response_class=HTMLResponse, tags=["general"])
async def demo():
    return HTML
