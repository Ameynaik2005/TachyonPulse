import asyncio
import os
import logging

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from streaming.sampling import collect_snapshot

from streaming.protocol import ProfilingSnapshot

app = FastAPI(title="TachyonPulse Streaming Server")

STREAM_INTERVAL = 2.0

logger = logging.getLogger(__name__)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws")
async def stream(websocket: WebSocket):
    await websocket.accept()

    seq = 0

    try:
        pid = int(os.getenv("TACHYON_TARGET_PID", "0"))

        while True:

            snapshot = await asyncio.to_thread(
                collect_snapshot,
                pid,
                STREAM_INTERVAL
            )

            seq += 1

            message = ProfilingSnapshot(
                seq=seq,
                **snapshot
            )

            await websocket.send_json(
                message.model_dump(mode="json")
            )

    except WebSocketDisconnect:
        logger.info("Client disconnected")

    except (ValueError, OSError, RuntimeError):
        logger.exception("Profiling failed")
        await websocket.close(code=1011)