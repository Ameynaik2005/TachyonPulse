import os
import uvicorn

from fastapi import FastAPI
from target_app.async_routes import router

app = FastAPI(
    title="TachyonPulse Target App",
    version="1.0.0"
)

app.include_router(router)


if __name__ == "__main__":
    print(f"Target App PID: {os.getpid()}")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )