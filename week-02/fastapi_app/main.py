from fastapi import FastAPI
from app.router import router
from app.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="Classic Models API",
    description="Customer API built with FastAPI + PostgreSQL (Twelve-Factor App)",
    version="1.0.0",
)

app.include_router(router)

logger.info("FastAPI application started.")
