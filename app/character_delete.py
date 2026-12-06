"""Delete persisted hero data (journal, receipts, analytics) for one character."""

from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import ActionReceipt, AnalyticsEvent, CharacterRecord, EventRecord


async def delete_character_owned(
    session: AsyncSession,
    *,
    character_id: str,
    owner_id: int,
) -> bool:
    record = await session.get(CharacterRecord, character_id)
    if not record or record.owner_id != owner_id:
        return False
    await session.execute(delete(EventRecord).where(EventRecord.character_id == character_id))
    await session.execute(delete(ActionReceipt).where(ActionReceipt.character_id == character_id))
    await session.execute(delete(AnalyticsEvent).where(AnalyticsEvent.character_id == character_id))
    await session.delete(record)
    return True


async def delete_all_characters_owned(session: AsyncSession, *, owner_id: int) -> int:
    ids = (
        await session.scalars(select(CharacterRecord.id).where(CharacterRecord.owner_id == owner_id))
    ).all()
    removed = 0
    for character_id in ids:
        if await delete_character_owned(session, character_id=character_id, owner_id=owner_id):
            removed += 1
    return removed