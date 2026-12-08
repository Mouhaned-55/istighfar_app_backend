from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.adhkar.schemas import Dhikr, DhikrCreate, DhikrUpdate
from app.adhkar.service import AdhkarService, get_service

router = APIRouter(prefix="/adhkar", tags=["adhkar"])

Service = Annotated[AdhkarService, Depends(get_service)]


@router.get("")
async def list_adhkar(service: Service) -> list[Dhikr]:
    return await service.list_adhkar()


@router.get("/{dhikr_id}")
async def get_dhikr(dhikr_id: int, service: Service) -> Dhikr:
    return await service.get_dhikr(dhikr_id)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_dhikr(data: DhikrCreate, service: Service) -> Dhikr:
    return await service.create_dhikr(data)


@router.patch("/{dhikr_id}")
async def update_dhikr(dhikr_id: int, data: DhikrUpdate, service: Service) -> Dhikr:
    return await service.update_dhikr(dhikr_id, data)


@router.delete("/{dhikr_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dhikr(dhikr_id: int, service: Service) -> None:
    await service.delete_dhikr(dhikr_id)
