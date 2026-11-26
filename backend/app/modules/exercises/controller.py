import re
import unicodedata
import uuid

from app.core.schemas import Page, PageParams
from app.modules.exercises.models import Exercise, ExerciseSource
from app.modules.exercises.region_mapping import Region, map_region
from app.modules.exercises.repository import ExerciseRepository
from app.modules.exercises.schemas import ExerciseCreate, ExerciseRead, ExerciseSummary
from app.modules.routines import DayFocus, compatible_regions


def build_custom_slug(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    base = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-") or "ejercicio"
    return f"custom-{base[:150]}-{uuid.uuid4().hex[:8]}"


class ExerciseController:
    def __init__(self, repository: ExerciseRepository):
        self.repository = repository

    async def list_exercises(
        self,
        *,
        query: str | None,
        region: Region | None,
        equipment: str | None,
        focus: DayFocus | None,
        pagination: PageParams,
    ) -> Page[ExerciseSummary]:
        allowed_regions = set(compatible_regions(focus)) if focus else None
        if region is not None:
            allowed_regions = {region} if allowed_regions is None else allowed_regions & {region}
        exercises, total = await self.repository.search(
            query=query,
            regions=allowed_regions,
            equipment=equipment,
            offset=pagination.offset,
            limit=pagination.page_size,
        )
        return Page(
            items=[ExerciseSummary.model_validate(exercise) for exercise in exercises],
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    async def get_exercise(self, exercise_id: uuid.UUID) -> ExerciseRead:
        return ExerciseRead.model_validate(await self.repository.get(exercise_id))

    async def create_custom_exercise(self, data: ExerciseCreate) -> ExerciseRead:
        region = data.region or map_region(data.primary_muscles, data.category)
        exercise = Exercise(
            name_es=data.name_es,
            name_en=data.name_en or data.name_es,
            slug=build_custom_slug(data.name_es),
            region=region,
            primary_muscles=data.primary_muscles,
            secondary_muscles=data.secondary_muscles,
            equipment=data.equipment,
            category=data.category,
            level=data.level,
            instructions=data.instructions,
            images=[],
            source=ExerciseSource.CUSTOM,
            is_active=True,
        )
        await self.repository.add(exercise)
        await self.repository.commit()
        return ExerciseRead.model_validate(exercise)
