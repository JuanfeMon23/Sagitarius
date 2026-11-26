import uuid
from datetime import datetime

from pydantic import BaseModel

from app.core.schemas import KilogramsTotal, WeightKg
from app.modules.exercises import ExerciseSummary
from app.modules.routines import DayFocus
from app.modules.sessions import Feeling, SetRead


class ExerciseSessionPoint(BaseModel):
    session_id: uuid.UUID
    started_at: datetime
    day_name: str
    sets_count: int
    max_weight_kg: KilogramsTotal
    estimated_one_rep_max_kg: KilogramsTotal
    volume_kg: KilogramsTotal
    feelings: dict[Feeling, int]


class ExerciseProgressRead(BaseModel):
    exercise: ExerciseSummary
    sessions: list[ExerciseSessionPoint]


class LastTimeRead(BaseModel):
    exercise_id: uuid.UUID
    session_id: uuid.UUID | None
    started_at: datetime | None
    sets: list[SetRead]


class DaySessionPoint(BaseModel):
    session_id: uuid.UUID
    started_at: datetime
    volume_kg: KilogramsTotal
    sets_done: int
    adherence: float


class DayProgressRead(BaseModel):
    routine_day_id: uuid.UUID
    day_name: str
    target_sets: int
    sessions: list[DaySessionPoint]


class TemplateLastSet(BaseModel):
    set_number: int
    reps: int
    weight_kg: WeightKg
    feeling: Feeling
    comment: str | None


class TemplateLastTime(BaseModel):
    session_id: uuid.UUID
    started_at: datetime
    sets: list[TemplateLastSet]


class TemplateExercise(BaseModel):
    exercise: ExerciseSummary
    position: int
    target_sets: int
    target_reps_min: int
    target_reps_max: int
    target_weight_kg: WeightKg | None
    rest_seconds: int
    notes: str | None
    last: TemplateLastTime | None


class DayTemplateRead(BaseModel):
    routine_day_id: uuid.UUID
    day_name: str
    day_focus: DayFocus
    exercises: list[TemplateExercise]
