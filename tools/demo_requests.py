"""Консольная демонстрация основных эндпоинтов; запустите сервер заранее."""
import asyncio
import json
import time
import httpx

URL = "http://127.0.0.1:8000"


def show(method, endpoint, code, data):
    print(f"\n{method} {endpoint} -> HTTP {code}")
    print(json.dumps(data, ensure_ascii=False, indent=2))


async def main():
    async with httpx.AsyncClient(base_url=URL, timeout=15) as client:
        for path in ("/", "/health"):
            r = await client.get(path)
            show("GET", path, r.status_code, r.json())

        start = time.monotonic()
        r = await client.post("/notify/email", params={"email": "test@example.com", "message": "Hello"})
        show("POST", "/notify/email", r.status_code, {**r.json(), "response_seconds": round(time.monotonic() - start, 3)})

        r = await client.post("/tasks/compute", json={"value": 21})
        show("POST", "/tasks/compute", r.status_code, r.json())

        ids = []
        for i in range(1, 4):
            r = await client.post("/tasks/process", json={"name": f"queue-{i}"})
            show("POST", "/tasks/process", r.status_code, r.json())
            ids.append(r.json()["task_id"])
        for id_ in ids:
            r = await client.get(f"/tasks/{id_}")
            show("GET", f"/tasks/{id_}", r.status_code, r.json())
        print("\nДля проверки WebSocket откройте /demo в браузере.")


if __name__ == "__main__":
    asyncio.run(main())
