# urls.py
from fastapi import FastAPI
from routers.cdr import router as cdr_router

def register_routers(app: FastAPI):
    app.include_router(cdr_router)
