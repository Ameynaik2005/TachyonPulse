
import os
import asyncio
import time

from fastapi import APIRouter

router = APIRouter()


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
        "blocked": 0.05
    }