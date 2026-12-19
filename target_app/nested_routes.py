import asyncio
import time

from fastapi import APIRouter

router = APIRouter()

#  Non-blacking coroutine chain
async def non_blocking_worker():
    await asyncio.sleep(0.2)
    return "Non-blocking work completed"

async def non_blocking_service():
    result = await non_blocking_worker()
    return result

@router.get("/nested-io")
async def nested_io():
    result = await non_blocking_service()
    return {"message": result}

# Blocking coroutine chain
async def blocking_worker():
    time.sleep(0.05)
    return "Blocking work completed"

async def blocking_service():
    result = await blocking_worker()
    return result

@router.get("/nested-block")
async def nested_block():
    result = await blocking_service()
    return {"message": result}