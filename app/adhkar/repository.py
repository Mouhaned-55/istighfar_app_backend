from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adhkar.models import DhikrModel
from app.adhkar.schemas import Dhikr, DhikrCreate
from app.database import get_session


class AdhkarRepository:
    """Reads and writes adhkar in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Dhikr]:
        rows = await self._session.scalars(select(DhikrModel).order_by(DhikrModel.id))
        return [Dhikr.model_validate(row) for row in rows]

    async def get_by_id(self, dhikr_id: int) -> Dhikr | None:
        row = await self._session.get(DhikrModel, dhikr_id)
        if row is None:
            return None
        return Dhikr.model_validate(row)

    async def get_by_text(self, text: str) -> Dhikr | None:
        row = await self._session.scalar(
            select(DhikrModel).where(DhikrModel.text == text)
        )
        if row is None:
            return None
        return Dhikr.model_validate(row)

    async def create(self, data: DhikrCreate) -> Dhikr:
        row = DhikrModel(
            text=data.text,
            transliteration=data.transliteration,
            target_count=data.target_count,
        )
        self._session.add(row)
        await self._session.commit()
        return Dhikr.model_validate(row)

    async def save(self, dhikr: Dhikr) -> Dhikr:
        row = await self._session.get(DhikrModel, dhikr.id)
        assert row is not None
        row.text = dhikr.text
        row.transliteration = dhikr.transliteration
        row.target_count = dhikr.target_count
        await self._session.commit()
        return Dhikr.model_validate(row)

    async def delete(self, dhikr_id: int) -> None:
        row = await self._session.get(DhikrModel, dhikr_id)
        if row is None:
            return
        await self._session.delete(row)
        await self._session.commit()


def get_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AdhkarRepository:
    return AdhkarRepository(session)
