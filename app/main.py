import os
import httpx

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response

app = FastAPI(title="Seedance API Proxy")

ARK_BASE_URL = os.getenv(
    "ARK_BASE_URL",
    "https://ark.cn-beijing.volces.com/api/v3"
).rstrip("/")

ARK_API_KEY = os.getenv("ARK_API_KEY")
PROXY_TOKEN = os.getenv("PROXY_TOKEN")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "seedance-proxy"}


async def forward_request(path: str, method: str, request: Request):
    if not ARK_API_KEY:
        raise HTTPException(status_code=500, detail="ARK_API_KEY not configured")

    if PROXY_TOKEN:
        token = request.headers.get("X-Proxy-Token")
        if token != PROXY_TOKEN:
            raise HTTPException(status_code=401, detail="Unauthorized")

    headers = {
        "Authorization": f"Bearer {ARK_API_KEY}",
        "Content-Type": request.headers.get("content-type", "application/json"),
    }

    body = await request.body() if method == "POST" else None

    params = dict(request.query_params) if method == "GET" else None

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            upstream = await client.request(
                method=method,
                url=f"{ARK_BASE_URL}/{path}",
                headers=headers,
                content=body,
                params=params,
            )
        except httpx.RequestError as exc:
            raise HTTPException(status_code=502, detail=str(exc))

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type"),
    )


@app.post("/contents/generations/tasks")
async def create_task(request: Request):
    return await forward_request(
        "contents/generations/tasks", "POST", request
    )


@app.get("/contents/generations/tasks/{task_id}")
async def get_task(task_id: str, request: Request):
    return await forward_request(
        f"contents/generations/tasks/{task_id}", "GET", request
    )
