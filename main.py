from fastapi import FastAPI

from app.adhkar.exceptions import (
    DhikrAlreadyExistsError,
    DhikrNotFoundError,
    dhikr_already_exists_handler,
    dhikr_not_found_handler,
)
from app.adhkar.router import router as adhkar_router
from app.health.router import router as health_router

app = FastAPI(title="Istighfar Backend")
app.add_exception_handler(DhikrAlreadyExistsError, dhikr_already_exists_handler)
app.add_exception_handler(DhikrNotFoundError, dhikr_not_found_handler)
app.include_router(health_router)
app.include_router(adhkar_router)
