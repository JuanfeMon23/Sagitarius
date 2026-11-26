import uuid
from itertools import groupby

from app.modules.exercises import ExerciseSummary
from app.modules.progress.metrics import compute_adherence, compute_volume, estimate_one_rep_max
from app.modules.progress.repository import ProgressRepository
from app.modules.progress.schemas import (
    DayProgressRead,
    DaySessionPoint,
    ExerciseProgressRead,
    ExerciseSessionPoint,
    LastTimeRead,
)
from app.modules.sessions import Feeling, SetLog, SetRead, WorkoutSession


def build_exercise_point(
    workout_session: WorkoutSession, sets: list[SetLog]
) -> ExerciseSessionPoint:
    feelings = {feeling: 0 for feeling in Feeling}
    for set_log in sets:
        feelings[set_log.feeling] += 1
    return ExerciseSessionPoint(
        session_id=workout_session.id,
        started_at=workout_session.started_at,
        day_name=workout_session.day_name,
        sets_count=len(sets),
        max_weight_kg=max(set_log.weight_kg for set_log in sets),
        estimated_one_rep_max_kg=max(
            estimate_one_rep_max(set_log.weight_kg, set_log.reps) for set_log in sets
        ),
        volume_kg=compute_volume((set_log.reps, set_log.weight_kg) for set_log in sets),
        feelings=feelings,
    )


class ProgressController:
    def __init__(self, repository: ProgressRepository):
        self.repository = repository

    async def get_exercise_progress(self, exercise_id: uuid.UUID) -> ExerciseProgressRead:
        exercise = await self.repository.get_exercise(exercise_id)
        rows = await self.repository.list_exercise_sets(exercise_id)
        points = [
            build_exercise_point(workout_session, [set_log for _, set_log in group])
            for workout_session, group in (
                (key, list(group)) for key, group in groupby(rows, key=lambda row: row[0])
            )
        ]
        return ExerciseProgressRead(
            exercise=ExerciseSummary.model_validate(exercise), sessions=points
        )

    async def get_last_time(self, exercise_id: uuid.UUID) -> LastTimeRead:
        await self.repository.get_exercise(exercise_id)
        last_session = await self.repository.get_last_finished_session(exercise_id)
        if last_session is None:
            return LastTimeRead(exercise_id=exercise_id, session_id=None, started_at=None, sets=[])
        sets = await self.repository.list_session_exercise_sets(last_session.id, exercise_id)
        return LastTimeRead(
            exercise_id=exercise_id,
            session_id=last_session.id,
            started_at=last_session.started_at,
            sets=[SetRead.model_validate(set_log) for set_log in sets],
        )

    async def get_day_progress(self, day_id: uuid.UUID) -> DayProgressRead:
        day = await self.repository.get_day(day_id)
        target_sets = await self.repository.sum_day_target_sets(day_id)
        rows = await self.repository.list_day_sessions(day_id)
        return DayProgressRead(
            routine_day_id=day.id,
            day_name=day.name,
            target_sets=target_sets,
            sessions=[
                DaySessionPoint(
                    session_id=workout_session.id,
                    started_at=workout_session.started_at,
                    volume_kg=volume,
                    sets_done=sets_done,
                    adherence=compute_adherence(sets_done=sets_done, sets_target=target_sets),
                )
                for workout_session, sets_done, volume in rows
            ],
        )
