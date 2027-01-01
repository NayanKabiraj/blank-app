"""The local web application: python main.py serve"""
from fastapi import FastAPI

from app.dashboard import router as pages
from app.routes import router as api

app = FastAPI(title="JungleThumb AI")
app.include_router(api, prefix="/api")
app.include_router(pages)
