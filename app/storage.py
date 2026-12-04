"""Хранение задач в Redis (по умолчанию) или учебном memory-режиме.

Для Redis используется асинхронный redis.asyncio, а каждому ключу задаётся TTL.
"""
import json
import logging
from uuid import uuid4
from app.config import settings

logger = logging.getLogger(__name__)


class MemoryStore:
    """Только для запуска демонстрации без установленного Redis."""

    def __init__(self):
        self.records: dict[str, dict] = {}

    async def create(self) -> str:
        task_id = str(uuid4())
        self.records[task_id] = {"status": "pending", "result": None}
        logger.info("Created task %s", task_id)
        return task_id

    async def get(self, task_id: str) -> dict | None:
        return self.records.get(task_id)

    async def update(self, task_id: str, status: str | None, result, fields: dict | None):
        rec = self.records.get(task_id)
        if rec is None:
            return
        if status is not None:
            rec["status"] = status
            logger.info("Task %s status=%s", task_id, status)
        if result is not None:
            rec["result"] = result
        if fields:
            rec.update(fields)

    async def close(self):
        pass


class RedisStore:
    """Промежуточный статус и результат как JSON в Redis; TTL обновляется на каждом шаге."""

    def __init__(self, client):
        self.redis = client

    @staticmethod
    def key(task_id: str):
        return f"lab7:task:{task_id}"

    async def create(self) -> str:
        task_id = str(uuid4())
        await self.redis.set(
            self.key(task_id), json.dumps({"status": "pending", "result": None}),
            ex=settings.task_ttl_seconds,
        )
        logger.info("Created Redis task %s with TTL=%ds", task_id, settings.task_ttl_seconds)
        return task_id

    async def get(self, task_id: str) -> dict | None:
        raw = await self.redis.get(self.key(task_id))
        return json.loads(raw) if raw is not None else None

    async def update(self, task_id: str, status: str | None, result, fields: dict | None):
        rec = await self.get(task_id)
        if rec is None:
            return
        if status is not None:
            rec["status"] = status
            logger.info("Task %s status=%s", task_id, status)
        if result is not None:
            rec["result"] = result
        if fields:
            rec.update(fields)
        await self.redis.set(self.key(task_id), json.dumps(rec, ensure_ascii=False), ex=settings.task_ttl_seconds)

    async def close(self):
        await self.redis.aclose()


_store: MemoryStore | RedisStore = MemoryStore()


async def configure_storage() -> None:
    global _store
    if settings.storage_backend.lower() == "memory":
        _store = MemoryStore()
        logger.warning("STORAGE_BACKEND=memory: деморежим, без Redis и TTL")
        return
    if settings.storage_backend.lower() != "redis":
        raise ValueError("STORAGE_BACKEND должен быть redis или memory")
    try:
        import redis.asyncio as redis
    except ImportError as exc:
        raise RuntimeError("Установите зависимости: uv sync (требуется redis)") from exc
    client = redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=3)
    try:
        await client.ping()
    except Exception as exc:
        await client.aclose()
        raise RuntimeError("Redis недоступен. Запустите Redis (docker compose up -d) или деморежим STORAGE_BACKEND=memory") from exc
    _store = RedisStore(client)
    logger.info("Redis connected (task TTL=%ds)", settings.task_ttl_seconds)


async def close_storage() -> None:
    await _store.close()


async def create_task() -> str:
    return await _store.create()


async def update_task(task_id: str, status: str | None = None, result=None, fields: dict | None = None) -> None:
    await _store.update(task_id, status, result, fields)


async def get_task(task_id: str) -> dict | None:
    return await _store.get(task_id)
