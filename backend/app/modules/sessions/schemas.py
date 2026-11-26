import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.schemas import KilogramsTotal, WeightKg
from app.modules.exercises import ExerciseSummary
from app.modules.routines import DayFocus
from app.modules.sessions.models import Feeling, SessionStatus


class SetCreate(BaseModel):
    session_exercise_id: uuid.UUID
    reps: int = Field(gt=0, le=1000)
    weight_kg: WeightKg
    feeling: Feeling
    comment: str | None = None


class SetUpdate(BaseModel):
    reps: int | None = Field(default=None, gt=0, le=1000)
    weight_kg: WeightKg | None = None
    feeling: Feeling | None = None
    comment: str | None = None


class SetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_exercise_id: uuid.UUID
    set_number: int
    reps: int
    weight_kg: WeightKg
    feeling: Feeling
    comment: str | None
    logged_at: datetime


class SessionCreate(BaseModel):
    routine_day_id: uuid.UUID
    notes: str | None = None


class SessionExerciseCreate(BaseModel):
    exercise_id: uuid.UUID


class SessionExerciseTarget(BaseModel):
    target_sets: int
    target_reps_min: int
    target_reps_max: int
    target_weight_kg: WeightKg | None
    rest_seconds: int
    notes: str | None


class SessionExerciseRead(BaseModel):
    id: uuid.UUID
    position: int
    exercise: ExerciseSummary
    target: SessionExerciseTarget | None
    sets: list[SetRead]


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    routine_day_id: uuid.UUID | None
    day_name: str
    day_focus: DayFocus
    started_at: datetime
    finished_at: datetime | None
    status: SessionStatus
    notes: str | None


class SessionDetail(SessionRead):
    exercises: list[SessionExerciseRead]


class SessionSummary(SessionRead):
    exercise_count: int
    set_count: int
    total_volume_kg: KilogramsTotal
