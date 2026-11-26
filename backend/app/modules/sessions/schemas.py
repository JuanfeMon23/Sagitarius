import uuid
from datetime import UTC, datetime
from typing import Self

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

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


TARGET_FIELDS = (
    "target_sets",
    "target_reps_min",
    "target_reps_max",
    "target_weight_kg",
    "rest_seconds",
    "notes",
)


class SessionExerciseTargetsInput(BaseModel):
    """The six editable targets of a session exercise; all optional, null clears a value."""

    target_sets: int | None = Field(default=None, gt=0, le=100)
    target_reps_min: int | None = Field(default=None, gt=0, le=1000)
    target_reps_max: int | None = Field(default=None, gt=0, le=1000)
    target_weight_kg: WeightKg | None = None
    rest_seconds: int | None = Field(default=None, ge=0, le=3600)
    notes: str | None = None

    @model_validator(mode="after")
    def check_rep_range(self) -> Self:
        if (
            self.target_reps_min is not None
            and self.target_reps_max is not None
            and self.target_reps_min > self.target_reps_max
        ):
            raise ValueError("target_reps_min no puede ser mayor que target_reps_max")
        return self


class LoggedSet(BaseModel):
    reps: int = Field(gt=0, le=1000)
    weight_kg: WeightKg
    feeling: Feeling
    comment: str | None = None


class LoggedExercise(SessionExerciseTargetsInput):
    exercise_id: uuid.UUID
    position: int = Field(gt=0, le=1000)
    sets: list[LoggedSet] = []


class SessionLogUpdate(BaseModel):
    """A workout registered after the fact: dates, notes and everything that was done."""

    started_at: AwareDatetime
    finished_at: AwareDatetime | None = None
    notes: str | None = None
    exercises: list[LoggedExercise] = []

    @field_validator("started_at")
    @classmethod
    def reject_future_start(cls, value: datetime) -> datetime:
        if value > datetime.now(UTC):
            raise ValueError("La fecha de inicio no puede estar en el futuro")
        return value

    @model_validator(mode="after")
    def check_finish_after_start(self) -> Self:
        if self.finished_at is not None and self.finished_at < self.started_at:
            raise ValueError("finished_at no puede ser anterior a started_at")
        return self


class SessionLogCreate(SessionLogUpdate):
    routine_day_id: uuid.UUID


class SessionExerciseTarget(BaseModel):
    target_sets: int | None
    target_reps_min: int | None
    target_reps_max: int | None
    target_weight_kg: WeightKg | None
    rest_seconds: int | None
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
