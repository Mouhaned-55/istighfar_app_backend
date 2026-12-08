from fastapi import Request
from fastapi.responses import JSONResponse


class DhikrAlreadyExistsError(Exception):
    """Raised when creating a dhikr whose text already exists."""


class DhikrNotFoundError(Exception):
    """Raised when no dhikr has the requested id."""


async def dhikr_already_exists_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Dhikr already exists"})


async def dhikr_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Dhikr not found"})
