import asyncio
import logging
import os

from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from streaming.hub import SnapshotHub
from streaming.sampling import collect_snapshot
from streaming.protocol import ProfilingSnapshot


STREAM_INTERVAL = 2.0
MAX_RETRIES = 2
RETRY_DELAY = 1.0

logger = logging.getLogger(__name__)

async def collect_window(pid):

    worker = asyncio.create_task(
        asyncio.to_thread(
            collect_snapshot,
            pid,
            STREAM_INTERVAL
        )
    )

    try:
        return await asyncio.shield(worker)

    except asyncio.CancelledError:

        with suppress(Exception):
            await worker

        raise

async def producer(hub):

    seq = 0
    retries = 0

    try:
        pid = int(os.getenv("TACHYON_TARGET_PID", "0"))

        if pid <= 0:
            raise ValueError("Invalid target PID")

        while True:

            await hub.has_clients.wait()

            try:
                snapshot = await collect_window(pid)

            except (ProcessLookupError, PermissionError, ValueError):
                raise

            except (RuntimeError, OSError):

                if retries >= MAX_RETRIES:
                    raise

                delay = RETRY_DELAY * (2 ** retries)

                retries += 1

                logger.warning(
                    "Sampling failed. Retry %s/%s in %.1fs",
                    retries,
                    MAX_RETRIES,
                    delay
                )

                await asyncio.sleep(delay)

                continue

            message = ProfilingSnapshot(
                seq=seq + 1,
                **snapshot
            )

            seq += 1

            retries = 0

            hub.broadcast(
                message.model_dump(mode="json")
            )

    except Exception:
        logger.exception("Streaming producer stopped")
        hub.fail()


@asynccontextmanager
async def lifespan(app):

    hub = SnapshotHub()

    app.state.hub = hub

    task = asyncio.create_task(producer(hub))

    try:
        yield

    finally:
        task.cancel()

        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(
    title="TachyonPulse Streaming Server",
    lifespan=lifespan
)


@app.get("/health")
async def health():
    return {"status": "ok"}


async def send_snapshots(websocket, queue):

    while True:

        snapshot = await queue.get()

        try:
            if snapshot is None:
                await websocket.close(code=1011)
                return

            await websocket.send_json(snapshot)

        finally:
            queue.task_done()


async def receive_messages(websocket):

    while True:

        message = await websocket.receive()

        if message["type"] == "websocket.disconnect":
            return


@app.websocket("/ws")
async def stream(websocket: WebSocket):

    hub = websocket.app.state.hub

    queue = hub.subscribe()

    tasks = []

    try:
        await websocket.accept()

        tasks = [
            asyncio.create_task(
                send_snapshots(websocket, queue)
            ),
            asyncio.create_task(
                receive_messages(websocket)
            )
        ]

        done, pending = await asyncio.wait(
            tasks,
            return_when=asyncio.FIRST_COMPLETED
        )

        for task in done:
            task.result()

    except (WebSocketDisconnect, OSError):
        logger.info("Client disconnected")

    finally:

        for task in tasks:
            task.cancel()

        try:
            await asyncio.gather(
                *tasks,
                return_exceptions=True
            )

        finally:
            hub.unsubscribe(queue)