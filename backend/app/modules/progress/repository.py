import uuid
from decimal import Decimal

from sqlalchemy import func, select

from app.core.exceptions import NotFoundError
from app.core.repository import BaseRepository
from app.modules.exercises import Exercise
from app.modules.routines import RoutineDay, RoutineDayExercise
from app.modules.sessions import SessionExercise, SessionStatus, SetLog, WorkoutSession


class ProgressRepository(BaseRepository):
    async def get_exercise(self, exercise_id: uuid.UUID) -> Exercise:
        return await self.get_or_raise(Exercise, exercise_id, "Ejercicio no encontrado")

    async def get_day(self, day_id: uuid.UUID) -> RoutineDay:
        return await self.get_or_raise(RoutineDay, day_id, "Día no encontrado")

    async def list_exercise_sets(
        self, exercise_id: uuid.UUID
    ) -> list[tuple[WorkoutSession, SetLog]]:
        """Every set of the exercise in finished sessions, oldest session first."""
        rows = await self.session.execute(
            select(WorkoutSession, SetLog)
            .join(SessionExercise, SessionExercise.session_id == WorkoutSession.id)
            .join(SetLog, SetLog.session_exercise_id == SessionExercise.id)
            .where(
                SessionExercise.exercise_id == exercise_id,
                WorkoutSession.status == SessionStatus.FINISHED,
            )
            .order_by(WorkoutSession.started_at, WorkoutSession.id, SetLog.set_number)
        )
        return [(workout_session, set_log) for workout_session, set_log in rows.all()]

    async def get_last_finished_session(self, exercise_id: uuid.UUID) -> WorkoutSession | None:
        """Most recent finished session that has at least one set of the exercise."""
        return await self.session.scalar(
            select(WorkoutSession)
            .join(SessionExercise, SessionExercise.session_id == WorkoutSession.id)
            .join(SetLog, SetLog.session_exercise_id == SessionExercise.id)
            .where(
                SessionExercise.exercise_id == exercise_id,
                WorkoutSession.status == SessionStatus.FINISHED,
            )
            .order_by(WorkoutSession.started_at.desc(), WorkoutSession.id.desc())
            .limit(1)
        )

    async def list_session_exercise_sets(
        self, session_id: uuid.UUID, exercise_id: uuid.UUID
    ) -> list[SetLog]:
        rows = await self.session.scalars(
            select(SetLog)
            .join(SessionExercise, SessionExercise.id == SetLog.session_exercise_id)
            .where(
                SessionExercise.session_id == session_id,
                SessionExercise.exercise_id == exercise_id,
            )
            .order_by(SetLog.set_number)
        )
        return list(rows.all())

    async def sum_day_target_sets(self, day_id: uuid.UUID) -> int:
        return await self.session.scalar(
            select(func.coalesce(func.sum(RoutineDayExercise.target_sets), 0)).where(
                RoutineDayExercise.day_id == day_id
            )
        )

    async def list_day_sessions(
        self, day_id: uuid.UUID
    ) -> list[tuple[WorkoutSession, int, Decimal]]:
        """Finished sessions of a day with sets done and volume, oldest first."""
        rows = await self.session.execute(
            select(
                WorkoutSession,
                func.count(SetLog.id),
                func.coalesce(func.sum(SetLog.reps * SetLog.weight_kg), 0),
            )
            .outerjoin(SessionExercise, SessionExercise.session_id == WorkoutSession.id)
            .outerjoin(SetLog, SetLog.session_exercise_id == SessionExercise.id)
            .where(
                WorkoutSession.routine_day_id == day_id,
                WorkoutSession.status == SessionStatus.FINISHED,
            )
            .group_by(WorkoutSession.id)
            .order_by(WorkoutSession.started_at, WorkoutSession.id)
        )
        return [tuple(row) for row in rows.all()]

    async def get_day_of_routine(self, routine_id: uuid.UUID, day_id: uuid.UUID) -> RoutineDay:
        day = await self.session.scalar(
            select(RoutineDay).where(RoutineDay.id == day_id, RoutineDay.routine_id == routine_id)
        )
        if day is None:
            raise NotFoundError("Día no encontrado")
        return day

    async def list_day_plan(self, day_id: uuid.UUID) -> list[tuple[RoutineDayExercise, Exercise]]:
        rows = await self.session.execute(
            select(RoutineDayExercise, Exercise)
            .join(Exercise, Exercise.id == RoutineDayExercise.exercise_id)
            .where(RoutineDayExercise.day_id == day_id)
            .order_by(RoutineDayExercise.position)
        )
        return [(day_exercise, exercise) for day_exercise, exercise in rows.all()]
