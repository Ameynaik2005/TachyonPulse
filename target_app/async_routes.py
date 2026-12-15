
import os
import asyncio
import time
import json

from fastapi import APIRouter

router = APIRouter()

BIG_JSON = json.dumps([
    {
        "id": i,
        "name": f"user{i}",
        "tags": ["a", "b", "c"]
    }
    for i in range(150_000)
])

@router.get("/health")
async def health():
    return {
        "status": "ok",
        "pid": os.getpid()
    }


@router.get("/slow-io")
async def slow_io():
    """Simulate a non-blocking I/O operation."""

    await asyncio.sleep(0.2)

    return {
        "waited": 0.2
    }

@router.get("/block")
async def block():
    """Intentionally block the event loop for 50 ms."""

    time.sleep(0.05)

    return {
        "blocked_for_ms": 50
    }

@router.get("/json-block")
async def json_block():
    """Intentionally block the event loop using JSON parsing."""

    data = json.loads(BIG_JSON)

    return {
        "items": len(data)
    }