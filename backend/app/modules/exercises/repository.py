import uuid
from collections.abc import Collection

from sqlalchemy import func, or_, select

from app.core.repository import BaseRepository
from app.modules.exercises.models import Exercise
from app.modules.exercises.region_mapping import Region


def escape_like(text_value: str) -> str:
    return text_value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class ExerciseRepository(BaseRepository):
    async def search(
        self,
        *,
        query: str | None,
        regions: Collection[Region] | None,
        equipment: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Exercise], int]:
        """Active exercises; `regions` is the allowed set (already intersected by the caller)."""
        conditions = [Exercise.is_active.is_(True)]
        if query:
            pattern = f"%{escape_like(query.strip())}%"
            conditions.append(
                or_(
                    Exercise.name_es.ilike(pattern, escape="\\"),
                    Exercise.name_en.ilike(pattern, escape="\\"),
                )
            )
        if regions is not None:
            conditions.append(Exercise.region.in_(list(regions)))
        if equipment:
            conditions.append(Exercise.equipment == equipment)

        total = await self.session.scalar(
            select(func.count()).select_from(Exercise).where(*conditions)
        )
        rows = await self.session.scalars(
            select(Exercise)
            .where(*conditions)
            .order_by(Exercise.name_es, Exercise.id)
            .offset(offset)
            .limit(limit)
        )
        return list(rows.all()), total

    async def get(self, exercise_id: uuid.UUID) -> Exercise:
        return await self.get_or_raise(Exercise, exercise_id, "Ejercicio no encontrado")
