import uuid
from collections.abc import Sequence

from app.core.exceptions import UnprocessableError
from app.modules.exercises import Exercise, ExerciseSummary
from app.modules.routines.compatibility import is_exercise_compatible
from app.modules.routines.exceptions import ExerciseNotCompatibleError
from app.modules.routines.models import DayFocus, Routine, RoutineDay, RoutineDayExercise
from app.modules.routines.repository import RoutineRepository
from app.modules.routines.schemas import (
    DayCreate,
    DayExerciseCreate,
    DayExerciseRead,
    DayExerciseUpdate,
    DayRead,
    DayUpdate,
    RoutineCreate,
    RoutineDetail,
    RoutineRead,
    RoutineUpdate,
)

NON_NULLABLE_TARGET_FIELDS = {"target_sets", "target_reps_min", "target_reps_max", "rest_seconds"}


def build_day_exercise_read(
    day_exercise: RoutineDayExercise, exercise: Exercise
) -> DayExerciseRead:
    return DayExerciseRead(
        id=day_exercise.id,
        position=day_exercise.position,
        exercise=ExerciseSummary.model_validate(exercise),
        target_sets=day_exercise.target_sets,
        target_reps_min=day_exercise.target_reps_min,
        target_reps_max=day_exercise.target_reps_max,
        target_weight_kg=day_exercise.target_weight_kg,
        rest_seconds=day_exercise.rest_seconds,
        notes=day_exercise.notes,
    )


def build_day_read(day: RoutineDay, exercises: Sequence[DayExerciseRead]) -> DayRead:
    return DayRead(
        id=day.id,
        routine_id=day.routine_id,
        name=day.name,
        focus=day.focus,
        position=day.position,
        exercises=list(exercises),
    )


class RoutineController:
    def __init__(self, repository: RoutineRepository):
        self.repository = repository

    # Routines

    async def list_routines(self, *, include_archived: bool) -> list[RoutineRead]:
        routines = await self.repository.list_routines(include_archived=include_archived)
        return [RoutineRead.model_validate(routine) for routine in routines]

    async def create_routine(self, data: RoutineCreate) -> RoutineRead:
        routine = await self.repository.add(Routine(name=data.name, description=data.description))
        await self.repository.commit()
        return RoutineRead.model_validate(routine)

    async def get_routine(self, routine_id: uuid.UUID) -> RoutineDetail:
        routine = await self.repository.get_routine(routine_id)
        days = await self.repository.list_days(routine_id)
        rows = await self.repository.list_day_exercises([day.id for day in days]) if days else []
        exercises_by_day: dict[uuid.UUID, list[DayExerciseRead]] = {day.id: [] for day in days}
        for day_exercise, exercise in rows:
            exercises_by_day[day_exercise.day_id].append(
                build_day_exercise_read(day_exercise, exercise)
            )
        return RoutineDetail(
            **RoutineRead.model_validate(routine).model_dump(),
            days=[build_day_read(day, exercises_by_day[day.id]) for day in days],
        )

    async def update_routine(self, routine_id: uuid.UUID, data: RoutineUpdate) -> RoutineRead:
        routine = await self.repository.get_routine(routine_id)
        changes = data.model_dump(exclude_unset=True)
        if changes.get("name") is not None:
            routine.name = changes["name"]
        if "description" in changes:
            routine.description = changes["description"]
        if changes.get("is_archived") is not None:
            routine.is_archived = changes["is_archived"]
        await self.repository.commit()
        await self.repository.refresh(routine)
        return RoutineRead.model_validate(routine)

    async def delete_routine(self, routine_id: uuid.UUID) -> None:
        routine = await self.repository.get_routine(routine_id)
        await self.repository.delete(routine)
        await self.repository.commit()

    # Days

    async def create_day(self, routine_id: uuid.UUID, data: DayCreate) -> DayRead:
        await self.repository.get_routine(routine_id)
        position = await self.repository.next_day_position(routine_id)
        day = await self.repository.add(
            RoutineDay(routine_id=routine_id, name=data.name, focus=data.focus, position=position)
        )
        await self.repository.commit()
        return build_day_read(day, [])

    async def update_day(
        self, routine_id: uuid.UUID, day_id: uuid.UUID, data: DayUpdate
    ) -> DayRead:
        day = await self.repository.get_day(routine_id, day_id)
        rows = await self.repository.list_day_exercises([day.id])
        if data.focus is not None and data.focus != day.focus:
            self._ensure_all_compatible(data.focus, [exercise for _, exercise in rows])
            day.focus = data.focus
        if data.name is not None:
            day.name = data.name
        await self.repository.commit()
        return build_day_read(day, [build_day_exercise_read(*row) for row in rows])

    async def delete_day(self, routine_id: uuid.UUID, day_id: uuid.UUID) -> None:
        day = await self.repository.get_day(routine_id, day_id)
        await self.repository.delete(day)
        await self.repository.commit()

    async def reorder_days(
        self, routine_id: uuid.UUID, ordered_ids: Sequence[uuid.UUID]
    ) -> list[DayRead]:
        await self.repository.get_routine(routine_id)
        days = await self.repository.reorder_days(routine_id, ordered_ids)
        await self.repository.commit()
        rows = await self.repository.list_day_exercises([day.id for day in days])
        exercises_by_day: dict[uuid.UUID, list[DayExerciseRead]] = {day.id: [] for day in days}
        for day_exercise, exercise in rows:
            exercises_by_day[day_exercise.day_id].append(
                build_day_exercise_read(day_exercise, exercise)
            )
        return [build_day_read(day, exercises_by_day[day.id]) for day in days]

    # Day exercises

    async def add_exercise_to_day(
        self, routine_id: uuid.UUID, day_id: uuid.UUID, data: DayExerciseCreate
    ) -> DayExerciseRead:
        day = await self.repository.get_day(routine_id, day_id)
        exercise = await self.repository.get_exercise(data.exercise_id)
        if not exercise.is_active:
            raise UnprocessableError(
                "Este ejercicio está desactivado y no se puede agregar", code="exercise_inactive"
            )
        self._ensure_all_compatible(day.focus, [exercise])
        position = await self.repository.next_day_exercise_position(day.id)
        day_exercise = await self.repository.add(
            RoutineDayExercise(
                day_id=day.id,
                exercise_id=exercise.id,
                position=position,
                **data.model_dump(exclude={"exercise_id"}),
            )
        )
        await self.repository.commit()
        return build_day_exercise_read(day_exercise, exercise)

    async def update_day_exercise(
        self,
        routine_id: uuid.UUID,
        day_id: uuid.UUID,
        day_exercise_id: uuid.UUID,
        data: DayExerciseUpdate,
    ) -> DayExerciseRead:
        await self.repository.get_day(routine_id, day_id)
        day_exercise, exercise = await self.repository.get_day_exercise(day_id, day_exercise_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            if value is None and field in NON_NULLABLE_TARGET_FIELDS:
                continue
            setattr(day_exercise, field, value)
        if day_exercise.target_reps_min > day_exercise.target_reps_max:
            raise UnprocessableError(
                "El mínimo de repeticiones no puede ser mayor que el máximo",
                code="invalid_rep_range",
            )
        await self.repository.commit()
        return build_day_exercise_read(day_exercise, exercise)

    async def remove_day_exercise(
        self, routine_id: uuid.UUID, day_id: uuid.UUID, day_exercise_id: uuid.UUID
    ) -> None:
        await self.repository.get_day(routine_id, day_id)
        day_exercise, _ = await self.repository.get_day_exercise(day_id, day_exercise_id)
        await self.repository.delete(day_exercise)
        await self.repository.commit()

    async def reorder_day_exercises(
        self, routine_id: uuid.UUID, day_id: uuid.UUID, ordered_ids: Sequence[uuid.UUID]
    ) -> list[DayExerciseRead]:
        await self.repository.get_day(routine_id, day_id)
        await self.repository.reorder_day_exercises(day_id, ordered_ids)
        await self.repository.commit()
        rows = await self.repository.list_day_exercises([day_id])
        return [build_day_exercise_read(*row) for row in rows]

    @staticmethod
    def _ensure_all_compatible(focus: DayFocus, exercises: Sequence[Exercise]) -> None:
        if not all(is_exercise_compatible(focus, exercise.region) for exercise in exercises):
            raise ExerciseNotCompatibleError()
