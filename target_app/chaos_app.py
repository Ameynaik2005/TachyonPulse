from fastapi import FastAPI

from target_app.chaos_routes import router

app = FastAPI(title="TachyonPulse Chaos Routes")
app.include_router(router)
