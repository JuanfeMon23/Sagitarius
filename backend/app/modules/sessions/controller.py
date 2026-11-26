import uuid
from collections import defaultdict

from app.core.exceptions import ConflictError, NotFoundError, UnprocessableError
from app.core.schemas import Page, PageParams
from app.modules.exercises import Exercise, ExerciseSummary
from app.modules.routines import (
    ExerciseNotCompatibleError,
    RoutineDayExercise,
    is_exercise_compatible,
)
from app.modules.sessions.exceptions import ActiveSessionExistsError, SessionNotInProgressError
from app.modules.sessions.models import SessionExercise, SessionStatus, SetLog, WorkoutSession
from app.modules.sessions.repository import SessionRepository
from app.modules.sessions.schemas import (
    SessionCreate,
    SessionDetail,
    SessionExerciseCreate,
    SessionExerciseRead,
    SessionExerciseTarget,
    SessionRead,
    SessionSummary,
    SetCreate,
    SetRead,
    SetUpdate,
)


def build_target(day_exercise: RoutineDayExercise | None) -> SessionExerciseTarget | None:
    if day_exercise is None:
        return None
    return SessionExerciseTarget(
        target_sets=day_exercise.target_sets,
        target_reps_min=day_exercise.target_reps_min,
        target_reps_max=day_exercise.target_reps_max,
        target_weight_kg=day_exercise.target_weight_kg,
        rest_seconds=day_exercise.rest_seconds,
        notes=day_exercise.notes,
    )


def build_session_exercise_read(
    session_exercise: SessionExercise,
    exercise: Exercise,
    day_exercise: RoutineDayExercise | None,
    sets: list[SetLog],
) -> SessionExerciseRead:
    return SessionExerciseRead(
        id=session_exercise.id,
        position=session_exercise.position,
        exercise=ExerciseSummary.model_validate(exercise),
        target=build_target(day_exercise),
        sets=[SetRead.model_validate(set_log) for set_log in sets],
    )


def ensure_in_progress(workout_session: WorkoutSession) -> None:
    if workout_session.status != SessionStatus.IN_PROGRESS:
        raise SessionNotInProgressError()


class SessionController:
    def __init__(self, repository: SessionRepository):
        self.repository = repository

    async def start_session(self, data: SessionCreate) -> SessionDetail:
        if await self.repository.get_active() is not None:
            raise ActiveSessionExistsError()
        day = await self.repository.get_day(data.routine_day_id)
        plan = await self.repository.list_day_plan(day.id)
        workout_session = await self.repository.create_workout_session(day, plan, data.notes)
        await self.repository.commit()
        return await self._build_detail(workout_session)

    async def get_active_session(self) -> SessionDetail:
        workout_session = await self.repository.get_active()
        if workout_session is None:
            raise NotFoundError("No hay una sesión activa", code="no_active_session")
        return await self._build_detail(workout_session)

    async def get_session(self, session_id: uuid.UUID) -> SessionDetail:
        return await self._build_detail(await self.repository.get_workout_session(session_id))

    async def list_history(self, pagination: PageParams) -> Page[SessionSummary]:
        rows, total = await self.repository.list_history(
            offset=pagination.offset, limit=pagination.page_size
        )
        items = [
            SessionSummary(
                **SessionRead.model_validate(workout_session).model_dump(),
                exercise_count=exercise_count,
                set_count=set_count,
                total_volume_kg=total_volume,
            )
            for workout_session, exercise_count, set_count, total_volume in rows
        ]
        return Page(items=items, total=total, page=pagination.page, page_size=pagination.page_size)

    async def finish_session(self, session_id: uuid.UUID) -> SessionDetail:
        workout_session = await self.repository.get_workout_session(session_id)
        ensure_in_progress(workout_session)
        await self.repository.finish_workout_session(workout_session)
        await self.repository.commit()
        return await self._build_detail(workout_session)

    async def add_exercise(
        self, session_id: uuid.UUID, data: SessionExerciseCreate
    ) -> SessionExerciseRead:
        workout_session = await self.repository.get_workout_session(session_id)
        ensure_in_progress(workout_session)
        exercise = await self.repository.get_exercise(data.exercise_id)
        if not exercise.is_active:
            raise UnprocessableError(
                "Este ejercicio está desactivado y no se puede agregar", code="exercise_inactive"
            )
        if not is_exercise_compatible(workout_session.day_focus, exercise.region):
            raise ExerciseNotCompatibleError()
        if await self.repository.session_has_exercise(session_id, exercise.id):
            raise ConflictError(
                "Este ejercicio ya está en la sesión", code="exercise_already_in_session"
            )
        session_exercise = await self.repository.add_session_exercise(session_id, exercise.id)
        await self.repository.commit()
        target = await self.repository.get_target(workout_session.routine_day_id, exercise.id)
        return build_session_exercise_read(session_exercise, exercise, target, [])

    async def skip_exercise(self, session_id: uuid.UUID, session_exercise_id: uuid.UUID) -> None:
        workout_session = await self.repository.get_workout_session(session_id)
        ensure_in_progress(workout_session)
        session_exercise = await self.repository.get_session_exercise(
            session_id, session_exercise_id
        )
        if await self.repository.count_sets(session_exercise.id) > 0:
            raise ConflictError(
                "No puedes saltar un ejercicio que ya tiene series registradas",
                code="exercise_has_sets",
            )
        await self.repository.delete(session_exercise)
        await self.repository.commit()

    async def log_set(self, session_id: uuid.UUID, data: SetCreate) -> SetRead:
        workout_session = await self.repository.get_workout_session(session_id)
        ensure_in_progress(workout_session)
        session_exercise = await self.repository.get_session_exercise(
            session_id, data.session_exercise_id
        )
        set_log = await self.repository.add_set(
            {
                **data.model_dump(exclude={"session_exercise_id"}),
                "session_exercise_id": session_exercise.id,
            }
        )
        await self.repository.commit()
        return SetRead.model_validate(set_log)

    async def update_set(self, set_id: uuid.UUID, data: SetUpdate) -> SetRead:
        set_log, workout_session = await self.repository.get_set_with_session(set_id)
        ensure_in_progress(workout_session)
        for field, value in data.model_dump(exclude_unset=True).items():
            if value is None and field != "comment":
                continue
            setattr(set_log, field, value)
        await self.repository.commit()
        return SetRead.model_validate(set_log)

    async def delete_set(self, set_id: uuid.UUID) -> None:
        set_log, workout_session = await self.repository.get_set_with_session(set_id)
        ensure_in_progress(workout_session)
        await self.repository.delete(set_log)
        await self.repository.close_set_number_gap(set_log.session_exercise_id, set_log.set_number)
        await self.repository.commit()

    async def _build_detail(self, workout_session: WorkoutSession) -> SessionDetail:
        rows = await self.repository.list_session_exercises(workout_session.id)
        sets_by_session_exercise: dict[uuid.UUID, list[SetLog]] = defaultdict(list)
        for set_log in await self.repository.list_sets(workout_session.id):
            sets_by_session_exercise[set_log.session_exercise_id].append(set_log)
        exercises = [
            build_session_exercise_read(
                session_exercise,
                exercise,
                await self.repository.get_target(workout_session.routine_day_id, exercise.id),
                sets_by_session_exercise[session_exercise.id],
            )
            for session_exercise, exercise in rows
        ]
        return SessionDetail(
            **SessionRead.model_validate(workout_session).model_dump(), exercises=exercises
        )
