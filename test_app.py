from fastapi import FastAPI
from choas import router
app=FastAPI()
app.include_router(router)
