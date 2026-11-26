import uuid
from collections.abc import Sequence

from sqlalchemy import select

from app.core.exceptions import NotFoundError
from app.core.repository import BaseRepository
from app.modules.exercises import Exercise
from app.modules.routines.models import Routine, RoutineDay, RoutineDayExercise


class RoutineRepository(BaseRepository):
    async def list_routines(self, *, include_archived: bool) -> list[Routine]:
        query = select(Routine).order_by(Routine.created_at.desc(), Routine.id)
        if not include_archived:
            query = query.where(Routine.is_archived.is_(False))
        return list((await self.session.scalars(query)).all())

    async def get_routine(self, routine_id: uuid.UUID) -> Routine:
        return await self.get_or_raise(Routine, routine_id, "Rutina no encontrada")

    async def list_days(self, routine_id: uuid.UUID) -> list[RoutineDay]:
        rows = await self.session.scalars(
            select(RoutineDay)
            .where(RoutineDay.routine_id == routine_id)
            .order_by(RoutineDay.position)
        )
        return list(rows.all())

    async def get_day(self, routine_id: uuid.UUID, day_id: uuid.UUID) -> RoutineDay:
        day = await self.session.scalar(
            select(RoutineDay).where(RoutineDay.id == day_id, RoutineDay.routine_id == routine_id)
        )
        if day is None:
            raise NotFoundError("Día no encontrado")
        return day

    async def next_day_position(self, routine_id: uuid.UUID) -> int:
        return await self.next_position(RoutineDay.position, RoutineDay.routine_id, routine_id)

    async def next_day_exercise_position(self, day_id: uuid.UUID) -> int:
        return await self.next_position(
            RoutineDayExercise.position, RoutineDayExercise.day_id, day_id
        )

    async def list_day_exercises(
        self, day_ids: Sequence[uuid.UUID]
    ) -> list[tuple[RoutineDayExercise, Exercise]]:
        rows = await self.session.execute(
            select(RoutineDayExercise, Exercise)
            .join(Exercise, Exercise.id == RoutineDayExercise.exercise_id)
            .where(RoutineDayExercise.day_id.in_(day_ids))
            .order_by(RoutineDayExercise.day_id, RoutineDayExercise.position)
        )
        return [(day_exercise, exercise) for day_exercise, exercise in rows.all()]

    async def get_day_exercise(
        self, day_id: uuid.UUID, day_exercise_id: uuid.UUID
    ) -> tuple[RoutineDayExercise, Exercise]:
        row = (
            await self.session.execute(
                select(RoutineDayExercise, Exercise)
                .join(Exercise, Exercise.id == RoutineDayExercise.exercise_id)
                .where(
                    RoutineDayExercise.id == day_exercise_id, RoutineDayExercise.day_id == day_id
                )
            )
        ).first()
        if row is None:
            raise NotFoundError("Ejercicio del día no encontrado")
        return row[0], row[1]

    async def get_exercise(self, exercise_id: uuid.UUID) -> Exercise:
        exercise = await self.session.get(Exercise, exercise_id)
        if exercise is None:
            raise NotFoundError("Ejercicio no encontrado")
        return exercise

    async def reorder_days(self, routine_id: uuid.UUID, ordered_ids: Sequence[uuid.UUID]):
        return await self.reorder(RoutineDay, RoutineDay.routine_id == routine_id, ordered_ids)

    async def reorder_day_exercises(self, day_id: uuid.UUID, ordered_ids: Sequence[uuid.UUID]):
        return await self.reorder(
            RoutineDayExercise, RoutineDayExercise.day_id == day_id, ordered_ids
        )
