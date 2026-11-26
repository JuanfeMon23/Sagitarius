import uuid
from collections import defaultdict

from app.core.exceptions import ConflictError, NotFoundError, UnprocessableError
from app.core.schemas import Page, PageParams
from app.modules.exercises import Exercise, ExerciseSummary
from app.modules.routines import DayFocus, ExerciseNotCompatibleError, is_exercise_compatible
from app.modules.sessions.exceptions import (
    ActiveSessionExistsError,
    SessionNotFinishedError,
    SessionNotInProgressError,
)
from app.modules.sessions.models import SessionExercise, SessionStatus, SetLog, WorkoutSession
from app.modules.sessions.repository import SessionRepository
from app.modules.sessions.schemas import (
    TARGET_FIELDS,
    LoggedExercise,
    SessionCreate,
    SessionDetail,
    SessionExerciseCreate,
    SessionExerciseRead,
    SessionExerciseTarget,
    SessionExerciseTargetsInput,
    SessionLogCreate,
    SessionLogUpdate,
    SessionRead,
    SessionSummary,
    SetCreate,
    SetRead,
    SetUpdate,
)


def build_target(session_exercise: SessionExercise) -> SessionExerciseTarget | None:
    """Targets snapshot of the session exercise; None when it has no target at all."""
    values = {field: getattr(session_exercise, field) for field in TARGET_FIELDS}
    if all(value is None for value in values.values()):
        return None
    return SessionExerciseTarget(**values)


def build_session_exercise_read(
    session_exercise: SessionExercise,
    exercise: Exercise,
    sets: list[SetLog],
) -> SessionExerciseRead:
    return SessionExerciseRead(
        id=session_exercise.id,
        position=session_exercise.position,
        exercise=ExerciseSummary.model_validate(exercise),
        target=build_target(session_exercise),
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
        return build_session_exercise_read(session_exercise, exercise, [])

    async def update_exercise_targets(
        self,
        session_id: uuid.UUID,
        session_exercise_id: uuid.UUID,
        data: SessionExerciseTargetsInput,
    ) -> SessionExerciseRead:
        await self.repository.get_workout_session(session_id)
        session_exercise = await self.repository.get_session_exercise(
            session_id, session_exercise_id
        )
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(session_exercise, field, value)
        minimum, maximum = session_exercise.target_reps_min, session_exercise.target_reps_max
        if minimum is not None and maximum is not None and minimum > maximum:
            raise UnprocessableError(
                "El mínimo de repeticiones no puede ser mayor que el máximo",
                code="invalid_rep_range",
            )
        await self.repository.commit()
        exercise = await self.repository.get_exercise(session_exercise.exercise_id)
        sets = [
            set_log
            for set_log in await self.repository.list_sets(session_id)
            if set_log.session_exercise_id == session_exercise.id
        ]
        return build_session_exercise_read(session_exercise, exercise, sets)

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

    async def log_session(self, data: SessionLogCreate) -> SessionDetail:
        day = await self.repository.get_day(data.routine_day_id)
        await self._validate_logged_exercises(day.focus, data.exercises)
        workout_session = await self.repository.create_logged_session(
            day,
            started_at=data.started_at,
            finished_at=data.finished_at or data.started_at,
            notes=data.notes,
            exercises=data.exercises,
        )
        await self.repository.commit()
        return await self._build_detail(workout_session)

    async def replace_log(self, session_id: uuid.UUID, data: SessionLogUpdate) -> SessionDetail:
        workout_session = await self.repository.get_workout_session(session_id)
        if workout_session.status != SessionStatus.FINISHED:
            raise SessionNotFinishedError()
        await self._validate_logged_exercises(workout_session.day_focus, data.exercises)
        await self.repository.replace_logged_session(
            workout_session,
            started_at=data.started_at,
            finished_at=data.finished_at or data.started_at,
            notes=data.notes,
            exercises=data.exercises,
        )
        await self.repository.commit()
        return await self._build_detail(workout_session)

    async def _validate_logged_exercises(
        self, focus: DayFocus, logged_exercises: list[LoggedExercise]
    ) -> None:
        exercise_ids = [logged.exercise_id for logged in logged_exercises]
        positions = [logged.position for logged in logged_exercises]
        if len(set(exercise_ids)) != len(exercise_ids):
            raise UnprocessableError(
                "Un ejercicio no puede repetirse en el registro", code="duplicate_exercise"
            )
        if len(set(positions)) != len(positions):
            raise UnprocessableError(
                "Las posiciones de los ejercicios no pueden repetirse", code="duplicate_position"
            )
        found = await self.repository.get_exercises_by_ids(exercise_ids)
        exercises = {exercise.id: exercise for exercise in found}
        for exercise_id in exercise_ids:
            exercise = exercises.get(exercise_id)
            if exercise is None:
                raise NotFoundError("Ejercicio no encontrado")
            if not exercise.is_active:
                raise UnprocessableError(
                    "Este ejercicio está desactivado y no se puede agregar",
                    code="exercise_inactive",
                )
            if not is_exercise_compatible(focus, exercise.region):
                raise ExerciseNotCompatibleError()

    async def _build_detail(self, workout_session: WorkoutSession) -> SessionDetail:
        rows = await self.repository.list_session_exercises(workout_session.id)
        sets_by_session_exercise: dict[uuid.UUID, list[SetLog]] = defaultdict(list)
        for set_log in await self.repository.list_sets(workout_session.id):
            sets_by_session_exercise[set_log.session_exercise_id].append(set_log)
        exercises = [
            build_session_exercise_read(
                session_exercise,
                exercise,
                sets_by_session_exercise[session_exercise.id],
            )
            for session_exercise, exercise in rows
        ]
        return SessionDetail(
            **SessionRead.model_validate(workout_session).model_dump(), exercises=exercises
        )
