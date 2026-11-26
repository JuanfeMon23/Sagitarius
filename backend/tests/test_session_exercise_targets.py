import importlib.util
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.modules.exercises.region_mapping import Region
from app.modules.routines.models import DayFocus, Routine, RoutineDay, RoutineDayExercise
from app.modules.sessions.models import (
    SessionExercise,
    SessionStatus,
    WorkoutSession,
)

MIGRATIONS_DIRECTORY = Path(__file__).parent.parent / "migrations" / "versions"
TARGET_COLUMNS = {
    "target_sets",
    "target_reps_min",
    "target_reps_max",
    "target_weight_kg",
    "rest_seconds",
    "notes",
}


def load_targets_migration():
    migration_path = next(MIGRATIONS_DIRECTORY.glob("*session_exercise_targets.py"))
    spec = importlib.util.spec_from_file_location("targets_migration", migration_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def create_finished_session(db_session, day: RoutineDay, **fields) -> WorkoutSession:
    workout = WorkoutSession(
        routine_day_id=day.id,
        day_name=day.name,
        day_focus=day.focus,
        status=SessionStatus.FINISHED,
        **fields,
    )
    db_session.add(workout)
    await db_session.flush()
    return workout


async def create_plan(db_session, create_exercise):
    exercise = await create_exercise("Sentadilla objetivos", Region.LOWER)
    routine = Routine(name="Rutina")
    db_session.add(routine)
    await db_session.flush()
    day = RoutineDay(routine_id=routine.id, name="Pierna", focus=DayFocus.LOWER, position=1)
    db_session.add(day)
    await db_session.flush()
    plan = RoutineDayExercise(
        day_id=day.id,
        exercise_id=exercise.id,
        position=1,
        target_sets=4,
        target_reps_min=6,
        target_reps_max=10,
        target_weight_kg=80,
        rest_seconds=120,
        notes="pausa abajo",
    )
    db_session.add(plan)
    await db_session.flush()
    return exercise, day


async def test_session_exercises_has_nullable_target_columns(db_connection):
    columns = await db_connection.run_sync(
        lambda sync_connection: {
            column["name"]: column
            for column in inspect(sync_connection).get_columns("session_exercises")
        }
    )

    assert TARGET_COLUMNS <= set(columns)
    assert all(columns[name]["nullable"] for name in TARGET_COLUMNS)


async def test_target_columns_default_to_null_for_exercises_added_on_the_fly(
    db_session, create_exercise
):
    exercise, day = await create_plan(db_session, create_exercise)
    workout = await create_finished_session(db_session, day)

    session_exercise = SessionExercise(session_id=workout.id, exercise_id=exercise.id, position=1)
    db_session.add(session_exercise)
    await db_session.flush()
    await db_session.refresh(session_exercise)

    assert session_exercise.target_sets is None
    assert session_exercise.target_weight_kg is None


@pytest.mark.parametrize(
    "invalid_targets",
    [
        {"target_sets": 0},
        {"target_reps_min": 0},
        {"target_reps_min": 12, "target_reps_max": 8},
        {"target_weight_kg": -1},
        {"rest_seconds": -5},
    ],
)
async def test_invalid_targets_are_rejected(db_session, create_exercise, invalid_targets):
    exercise, day = await create_plan(db_session, create_exercise)
    workout = await create_finished_session(db_session, day)

    db_session.add(
        SessionExercise(
            session_id=workout.id, exercise_id=exercise.id, position=1, **invalid_targets
        )
    )

    with pytest.raises(IntegrityError):
        await db_session.flush()


async def test_valid_targets_are_stored(db_session, create_exercise):
    exercise, day = await create_plan(db_session, create_exercise)
    workout = await create_finished_session(db_session, day)

    session_exercise = SessionExercise(
        session_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        target_sets=3,
        target_reps_min=8,
        target_reps_max=8,
        target_weight_kg=0,
        rest_seconds=0,
        notes="editado en la sesión",
    )
    db_session.add(session_exercise)

    await db_session.flush()


async def test_backfill_copies_plan_targets_into_existing_session_exercises(
    db_session, create_exercise
):
    exercise, day = await create_plan(db_session, create_exercise)
    workout = await create_finished_session(db_session, day)
    matching = SessionExercise(session_id=workout.id, exercise_id=exercise.id, position=1)
    other_exercise = await create_exercise("Otro ejercicio", Region.LOWER)
    unplanned = SessionExercise(session_id=workout.id, exercise_id=other_exercise.id, position=2)
    db_session.add_all([matching, unplanned])
    await db_session.flush()

    await db_session.execute(text(load_targets_migration().BACKFILL_SQL))
    await db_session.refresh(matching)
    await db_session.refresh(unplanned)

    assert matching.target_sets == 4
    assert (matching.target_reps_min, matching.target_reps_max) == (6, 10)
    assert float(matching.target_weight_kg) == 80
    assert matching.rest_seconds == 120
    assert matching.notes == "pausa abajo"
    assert unplanned.target_sets is None


async def test_backfill_skips_sessions_whose_day_was_deleted(db_session, create_exercise):
    exercise, day = await create_plan(db_session, create_exercise)
    workout = await create_finished_session(db_session, day)
    orphan = SessionExercise(session_id=workout.id, exercise_id=exercise.id, position=1)
    db_session.add(orphan)
    await db_session.flush()
    workout.routine_day_id = None
    await db_session.flush()

    await db_session.execute(text(load_targets_migration().BACKFILL_SQL))
    await db_session.refresh(orphan)

    assert orphan.target_sets is None


async def test_started_at_accepts_a_past_date_chosen_by_the_client(db_session, create_exercise):
    _, day = await create_plan(db_session, create_exercise)
    past_start = datetime.now(UTC) - timedelta(days=10)

    workout = await create_finished_session(
        db_session, day, started_at=past_start, finished_at=past_start + timedelta(hours=1)
    )
    await db_session.refresh(workout)

    assert workout.started_at == past_start


async def test_finished_at_before_started_at_is_rejected_for_past_dates(
    db_session, create_exercise
):
    _, day = await create_plan(db_session, create_exercise)
    past_start = datetime.now(UTC) - timedelta(days=10)

    with pytest.raises(IntegrityError):
        await create_finished_session(
            db_session, day, started_at=past_start, finished_at=past_start - timedelta(hours=1)
        )
