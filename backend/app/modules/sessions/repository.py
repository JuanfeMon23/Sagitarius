import uuid
from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal

from sqlalchemy import delete, distinct, func, select, update
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import NotFoundError
from app.core.repository import BaseRepository
from app.modules.exercises import Exercise
from app.modules.routines import RoutineDay, RoutineDayExercise
from app.modules.sessions.exceptions import ActiveSessionExistsError
from app.modules.sessions.models import SessionExercise, SessionStatus, SetLog, WorkoutSession
from app.modules.sessions.schemas import TARGET_FIELDS, LoggedExercise


class SessionRepository(BaseRepository):
    # Sessions

    async def get_active(self) -> WorkoutSession | None:
        return await self.session.scalar(
            select(WorkoutSession).where(WorkoutSession.status == SessionStatus.IN_PROGRESS)
        )

    async def get_workout_session(self, session_id: uuid.UUID) -> WorkoutSession:
        return await self.get_or_raise(WorkoutSession, session_id, "Sesión no encontrada")

    async def get_day(self, day_id: uuid.UUID) -> RoutineDay:
        return await self.get_or_raise(RoutineDay, day_id, "Día no encontrado")

    async def list_day_plan(self, day_id: uuid.UUID) -> list[RoutineDayExercise]:
        rows = await self.session.scalars(
            select(RoutineDayExercise)
            .where(RoutineDayExercise.day_id == day_id)
            .order_by(RoutineDayExercise.position)
        )
        return list(rows.all())

    async def create_workout_session(
        self, day: RoutineDay, plan: Sequence[RoutineDayExercise], notes: str | None
    ) -> WorkoutSession:
        """Insert the session with its day snapshot and a copy of the plan.

        The partial unique index allows one in-progress session; losing a race maps to 409.
        """
        workout_session = WorkoutSession(
            routine_day_id=day.id, day_name=day.name, day_focus=day.focus, notes=notes
        )
        self.session.add(workout_session)
        try:
            await self.session.flush()
        except IntegrityError as error:
            await self.session.rollback()
            raise ActiveSessionExistsError() from error
        for position, day_exercise in enumerate(plan, start=1):
            self.session.add(
                SessionExercise(
                    session_id=workout_session.id,
                    exercise_id=day_exercise.exercise_id,
                    position=position,
                    **{field: getattr(day_exercise, field) for field in TARGET_FIELDS},
                )
            )
        await self.session.flush()
        return workout_session

    async def create_logged_session(
        self,
        day: RoutineDay,
        *,
        started_at: datetime,
        finished_at: datetime,
        notes: str | None,
        exercises: Sequence[LoggedExercise],
    ) -> WorkoutSession:
        """Insert an already finished session (no clash with the in-progress index)."""
        workout_session = WorkoutSession(
            routine_day_id=day.id,
            day_name=day.name,
            day_focus=day.focus,
            started_at=started_at,
            finished_at=finished_at,
            status=SessionStatus.FINISHED,
            notes=notes,
        )
        self.session.add(workout_session)
        await self.session.flush()
        await self.write_logged_exercises(workout_session.id, exercises)
        return workout_session

    async def replace_logged_session(
        self,
        workout_session: WorkoutSession,
        *,
        started_at: datetime,
        finished_at: datetime,
        notes: str | None,
        exercises: Sequence[LoggedExercise],
    ) -> None:
        """Overwrite dates, notes, exercises, targets and sets of a finished session."""
        await self.session.execute(
            delete(SessionExercise).where(SessionExercise.session_id == workout_session.id)
        )
        workout_session.started_at = started_at
        workout_session.finished_at = finished_at
        workout_session.notes = notes
        await self.session.flush()
        await self.write_logged_exercises(workout_session.id, exercises)

    async def write_logged_exercises(
        self, session_id: uuid.UUID, exercises: Sequence[LoggedExercise]
    ) -> None:
        for logged in exercises:
            session_exercise = SessionExercise(
                session_id=session_id,
                exercise_id=logged.exercise_id,
                position=logged.position,
                **{field: getattr(logged, field) for field in TARGET_FIELDS},
            )
            self.session.add(session_exercise)
            await self.session.flush()
            for set_number, logged_set in enumerate(logged.sets, start=1):
                self.session.add(
                    SetLog(
                        session_exercise_id=session_exercise.id,
                        set_number=set_number,
                        reps=logged_set.reps,
                        weight_kg=logged_set.weight_kg,
                        feeling=logged_set.feeling,
                        comment=logged_set.comment,
                    )
                )
        await self.session.flush()

    async def get_exercises_by_ids(self, exercise_ids: Sequence[uuid.UUID]) -> list[Exercise]:
        rows = await self.session.scalars(select(Exercise).where(Exercise.id.in_(exercise_ids)))
        return list(rows.all())

    async def finish_workout_session(self, workout_session: WorkoutSession) -> None:
        workout_session.finished_at = func.now()
        workout_session.status = SessionStatus.FINISHED
        await self.session.flush()
        await self.session.refresh(workout_session)

    async def list_history(
        self, *, offset: int, limit: int
    ) -> tuple[list[tuple[WorkoutSession, int, int, Decimal]], int]:
        total = await self.session.scalar(select(func.count()).select_from(WorkoutSession))
        rows = await self.session.execute(
            select(
                WorkoutSession,
                func.count(distinct(SessionExercise.id)),
                func.count(SetLog.id),
                func.coalesce(func.sum(SetLog.reps * SetLog.weight_kg), 0),
            )
            .outerjoin(SessionExercise, SessionExercise.session_id == WorkoutSession.id)
            .outerjoin(SetLog, SetLog.session_exercise_id == SessionExercise.id)
            .group_by(WorkoutSession.id)
            .order_by(WorkoutSession.started_at.desc(), WorkoutSession.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return [tuple(row) for row in rows.all()], total

    # Detail

    async def list_session_exercises(
        self, session_id: uuid.UUID
    ) -> list[tuple[SessionExercise, Exercise]]:
        rows = await self.session.execute(
            select(SessionExercise, Exercise)
            .join(Exercise, Exercise.id == SessionExercise.exercise_id)
            .where(SessionExercise.session_id == session_id)
            .order_by(SessionExercise.position)
        )
        return [(session_exercise, exercise) for session_exercise, exercise in rows.all()]

    async def list_sets(self, session_id: uuid.UUID) -> list[SetLog]:
        rows = await self.session.scalars(
            select(SetLog)
            .join(SessionExercise, SessionExercise.id == SetLog.session_exercise_id)
            .where(SessionExercise.session_id == session_id)
            .order_by(SetLog.set_number)
        )
        return list(rows.all())

    # Session exercises

    async def get_exercise(self, exercise_id: uuid.UUID) -> Exercise:
        return await self.get_or_raise(Exercise, exercise_id, "Ejercicio no encontrado")

    async def get_session_exercise(
        self, session_id: uuid.UUID, session_exercise_id: uuid.UUID
    ) -> SessionExercise:
        session_exercise = await self.session.scalar(
            select(SessionExercise).where(
                SessionExercise.id == session_exercise_id, SessionExercise.session_id == session_id
            )
        )
        if session_exercise is None:
            raise NotFoundError("Ejercicio de la sesión no encontrado")
        return session_exercise

    async def session_has_exercise(self, session_id: uuid.UUID, exercise_id: uuid.UUID) -> bool:
        found = await self.session.scalar(
            select(SessionExercise.id).where(
                SessionExercise.session_id == session_id, SessionExercise.exercise_id == exercise_id
            )
        )
        return found is not None

    async def add_session_exercise(
        self, session_id: uuid.UUID, exercise_id: uuid.UUID
    ) -> SessionExercise:
        position = await self.next_position(
            SessionExercise.position, SessionExercise.session_id, session_id
        )
        session_exercise = SessionExercise(
            session_id=session_id, exercise_id=exercise_id, position=position
        )
        self.session.add(session_exercise)
        await self.session.flush()
        return session_exercise

    async def count_sets(self, session_exercise_id: uuid.UUID) -> int:
        return await self.session.scalar(
            select(func.count())
            .select_from(SetLog)
            .where(SetLog.session_exercise_id == session_exercise_id)
        )

    # Sets

    async def add_set(self, set_log_fields: dict) -> SetLog:
        set_number = await self.next_position(
            SetLog.set_number, SetLog.session_exercise_id, set_log_fields["session_exercise_id"]
        )
        set_log = SetLog(set_number=set_number, **set_log_fields)
        self.session.add(set_log)
        await self.session.flush()
        return set_log

    async def get_set_with_session(self, set_id: uuid.UUID) -> tuple[SetLog, WorkoutSession]:
        row = (
            await self.session.execute(
                select(SetLog, WorkoutSession)
                .join(SessionExercise, SessionExercise.id == SetLog.session_exercise_id)
                .join(WorkoutSession, WorkoutSession.id == SessionExercise.session_id)
                .where(SetLog.id == set_id)
            )
        ).first()
        if row is None:
            raise NotFoundError("Serie no encontrada")
        return row[0], row[1]

    async def close_set_number_gap(self, session_exercise_id: uuid.UUID, removed_number: int):
        await self.session.execute(
            update(SetLog)
            .where(
                SetLog.session_exercise_id == session_exercise_id,
                SetLog.set_number > removed_number,
            )
            .values(set_number=SetLog.set_number - 1)
        )
