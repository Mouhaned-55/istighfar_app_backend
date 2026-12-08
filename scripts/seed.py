"""Insert the default adhkar. Safe to run more than once.

Run with: uv run python -m scripts.seed
"""

import asyncio

from sqlalchemy.dialects.postgresql import insert

from app.adhkar.defaults import DEFAULT_ADHKAR
from app.adhkar.models import DhikrModel
from app.database import SessionLocal, engine


async def main() -> None:
    rows = [
        {"text": text, "transliteration": transliteration}
        for text, transliteration in DEFAULT_ADHKAR
    ]
    async with SessionLocal() as session:
        # `text` is unique, so rows that already exist are skipped.
        statement = (
            insert(DhikrModel)
            .values(rows)
            .on_conflict_do_nothing(index_elements=["text"])
            .returning(DhikrModel.id)
        )
        result = await session.execute(statement)
        await session.commit()
        added = len(result.all())
    await engine.dispose()
    print(f"Added {added} adhkar ({len(DEFAULT_ADHKAR) - added} already there).")


if __name__ == "__main__":
    asyncio.run(main())
