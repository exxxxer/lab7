from fastapi import FastAPI
from app.config import settings
from app.routers import tasks, websocket

app = FastAPI(title=settings.app_name)
app.include_router(tasks.router)
app.include_router(tasks.notify_router)
app.include_router(websocket.router)


@app.get("/", tags=["general"])
async def root():
    return {"message": "Hello, Async FastAPI!"}
