"""Тесты API без внешнего Redis: для интеграции с Redis нужен Docker Redis."""
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app
from app.storage import RedisStore


@pytest.fixture(scope="module")
def client():
    settings.storage_backend = "memory"
    settings.task_steps = 4
    settings.task_step_delay = 0.08
    with TestClient(app) as c:
        yield c


def until_complete(client, task_id, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        status = client.get(f"/tasks/{task_id}").json()
        if status["status"] == "completed":
            return status
        time.sleep(0.03)
    pytest.fail(f"Task {task_id} did not complete in time")


def test_root_docs_and_health(client):
    assert client.get("/").json() == {"message": "Hello, Async FastAPI!"}
    assert client.get("/docs").status_code == 200
    assert client.get("/health").json()["storage_backend"] == "memory"


def test_notification(client):
    r = client.post("/notify/email", params={"email": "test@example.com", "message": "Hello"})
    assert r.status_code == 200
    assert "background" in r.json()["status"]


def test_polling(client):
    r = client.post("/tasks/process", json={"name": "first"})
    assert r.status_code == 200
    task_id = r.json()["task_id"]
    assert client.get(f"/tasks/{task_id}").status_code == 200
    assert until_complete(client, task_id)["result"] == {"output": "Processed first"}
    assert client.get("/tasks/not-an-id").status_code == 404


def test_sequential_queue(client):
    ids = [client.post("/tasks/process", json={"name": str(i)}).json()["task_id"] for i in range(3)]
    statuses = [client.get(f"/tasks/{i}").json()["status"] for i in ids]
    assert statuses.count("running") <= 1
    assert "pending" in statuses or "running" in statuses
    for id_ in ids:
        assert until_complete(client, id_)["status"] == "completed"


def test_to_thread_nonblocking(client):
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(lambda: client.post("/tasks/compute", json={"value": 21}))
        time.sleep(0.1)
        start = time.monotonic()
        result = client.get("/")
        elapsed = time.monotonic() - start
        assert result.status_code == 200
        assert elapsed < 1.5, "Сервер не должен блокировать GET / при выполнении compute"
        assert future.result(timeout=5).json() == {"computed": 42}


def test_websocket(client):
    id_ = client.post("/tasks/process", json={"name": "ws"}).json()["task_id"]
    messages = []
    with client.websocket_connect(f"/ws/task/{id_}") as websocket:
        while True:
            data = websocket.receive_json()
            messages.append(data)
            if data.get("status") in ("completed", "error"):
                break
    assert messages[-1]["status"] == "completed"
    assert len(messages) >= 1


def test_callback_blocked(client):
    id_ = client.post("/tasks/process", json={"name": "callback", "callback_url": "http://example.com/hook"}).json()["task_id"]
    result = until_complete(client, id_)
    # callback_state может записаться асинхронно сразу после завершения основного расчёта
    deadline = time.monotonic() + 2
    while "callback_status" not in result and time.monotonic() < deadline:
        time.sleep(0.03)
        result = client.get(f"/tasks/{id_}").json()
    assert result["callback_status"] == "blocked"


class FakeRedis:
    def __init__(self):
        self.data = {}
        self.ttls = {}

    async def set(self, key, value, ex):
        self.data[key] = value
        self.ttls[key] = ex

    async def get(self, key):
        return self.data.get(key)

    async def aclose(self):
        pass


def test_redis_store_uses_ttl():
    async def check():
        fake = FakeRedis()
        store = RedisStore(fake)
        task_id = await store.create()
        assert fake.ttls[store.key(task_id)] == settings.task_ttl_seconds
        await store.update(task_id, "completed", {"output": "yes"}, None)
        value = await store.get(task_id)
        assert value["status"] == "completed"
        assert value["result"]["output"] == "yes"
        assert fake.ttls[store.key(task_id)] == settings.task_ttl_seconds
    asyncio.run(check())
