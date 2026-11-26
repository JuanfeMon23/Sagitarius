import uuid
from collections.abc import Sequence
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from app.core.exceptions import NotFoundError, UnprocessableError


class BaseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self) -> None:
        await self.session.commit()

    async def add[ModelT](self, entity: ModelT) -> ModelT:
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def delete(self, entity: Any) -> None:
        await self.session.delete(entity)

    async def refresh(self, entity: Any) -> None:
        """Reload server-side values (timestamps) after an UPDATE."""
        await self.session.refresh(entity)

    async def get_or_raise[ModelT](
        self, model: type[ModelT], entity_id: uuid.UUID, not_found_message: str
    ) -> ModelT:
        entity = await self.session.get(model, entity_id)
        if entity is None:
            raise NotFoundError(not_found_message)
        return entity

    async def next_position(
        self,
        position_column: InstrumentedAttribute,
        scope_column: InstrumentedAttribute,
        scope_value: Any,
    ) -> int:
        """Next free position (starting at 1) within a scope such as a routine or a day."""
        highest = await self.session.scalar(
            select(func.coalesce(func.max(position_column), 0)).where(scope_column == scope_value)
        )
        return highest + 1

    async def reorder[ModelT](
        self,
        model: type[ModelT],
        scope_condition: Any,
        ordered_ids: Sequence[uuid.UUID],
    ) -> list[ModelT]:
        """Renumber rows 1..n following ordered_ids in the current transaction.

        The unique constraints on (scope, position) are deferrable, so rows can swap places;
        they are checked right after the flush so a violation surfaces inside the request.
        """
        rows = list((await self.session.scalars(select(model).where(scope_condition))).all())
        rows_by_id = {row.id: row for row in rows}
        if len(ordered_ids) != len(set(ordered_ids)) or set(ordered_ids) != set(rows_by_id):
            raise UnprocessableError(
                "La lista de ids debe contener exactamente los elementos actuales, sin repetir",
                code="invalid_order",
            )
        for new_position, row_id in enumerate(ordered_ids, start=1):
            rows_by_id[row_id].position = new_position
        await self.session.flush()
        await self.session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
        return [rows_by_id[row_id] for row_id in ordered_ids]
