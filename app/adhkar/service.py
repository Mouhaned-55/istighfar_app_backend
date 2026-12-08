from typing import Annotated

from fastapi import Depends

from app.adhkar.exceptions import DhikrAlreadyExistsError, DhikrNotFoundError
from app.adhkar.repository import AdhkarRepository, get_repository
from app.adhkar.schemas import Dhikr, DhikrCreate, DhikrUpdate


class AdhkarService:
    def __init__(self, repository: AdhkarRepository) -> None:
        self._repository = repository

    async def list_adhkar(self) -> list[Dhikr]:
        return await self._repository.list_all()

    async def get_dhikr(self, dhikr_id: int) -> Dhikr:
        dhikr = await self._repository.get_by_id(dhikr_id)
        if dhikr is None:
            raise DhikrNotFoundError(dhikr_id)
        return dhikr

    async def create_dhikr(self, data: DhikrCreate) -> Dhikr:
        # data.text is already trimmed by the schema.
        await self._ensure_text_is_unique(data.text)
        return await self._repository.create(data)

    async def update_dhikr(self, dhikr_id: int, data: DhikrUpdate) -> Dhikr:
        dhikr = await self.get_dhikr(dhikr_id)
        # exclude_unset: only the fields the client actually sent.
        changes = data.model_dump(exclude_unset=True)
        if "text" in changes:
            await self._ensure_text_is_unique(changes["text"], ignore_id=dhikr_id)
        return await self._repository.save(dhikr.model_copy(update=changes))

    async def delete_dhikr(self, dhikr_id: int) -> None:
        await self.get_dhikr(dhikr_id)  # raises 404 if missing
        await self._repository.delete(dhikr_id)

    async def _ensure_text_is_unique(
        self, text: str, ignore_id: int | None = None
    ) -> None:
        existing = await self._repository.get_by_text(text)
        if existing is not None and existing.id != ignore_id:
            raise DhikrAlreadyExistsError(text)


def get_service(
    repository: Annotated[AdhkarRepository, Depends(get_repository)],
) -> AdhkarService:
    return AdhkarService(repository)
