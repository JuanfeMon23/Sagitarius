import uuid
from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.schemas import WeightKg
from app.modules.exercises import ExerciseSummary
from app.modules.routines.models import DayFocus


def strip_required_name(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        raise ValueError("El nombre no puede estar vacío")
    return stripped


class RoutineCreate(BaseModel):
    name: str = Field(max_length=120)
    description: str | None = None

    _strip_name = field_validator("name")(strip_required_name)


class RoutineUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    description: str | None = None
    is_archived: bool | None = None

    _strip_name = field_validator("name")(strip_required_name)


class RoutineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class DayCreate(BaseModel):
    name: str = Field(max_length=120)
    focus: DayFocus

    _strip_name = field_validator("name")(strip_required_name)


class DayUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    focus: DayFocus | None = None

    _strip_name = field_validator("name")(strip_required_name)


class DayExerciseTargets(BaseModel):
    target_sets: int = Field(gt=0, le=100)
    target_reps_min: int = Field(gt=0, le=1000)
    target_reps_max: int = Field(gt=0, le=1000)
    target_weight_kg: WeightKg | None = None
    rest_seconds: int = Field(default=90, ge=0, le=3600)
    notes: str | None = None

    @model_validator(mode="after")
    def check_rep_range(self) -> Self:
        if self.target_reps_min > self.target_reps_max:
            raise ValueError("target_reps_min no puede ser mayor que target_reps_max")
        return self


class DayExerciseCreate(DayExerciseTargets):
    exercise_id: uuid.UUID


class DayExerciseUpdate(BaseModel):
    target_sets: int | None = Field(default=None, gt=0, le=100)
    target_reps_min: int | None = Field(default=None, gt=0, le=1000)
    target_reps_max: int | None = Field(default=None, gt=0, le=1000)
    target_weight_kg: WeightKg | None = None
    rest_seconds: int | None = Field(default=None, ge=0, le=3600)
    notes: str | None = None


class DayExerciseRead(BaseModel):
    id: uuid.UUID
    position: int
    exercise: ExerciseSummary
    target_sets: int
    target_reps_min: int
    target_reps_max: int
    target_weight_kg: WeightKg | None
    rest_seconds: int
    notes: str | None


class DayRead(BaseModel):
    id: uuid.UUID
    routine_id: uuid.UUID
    name: str
    focus: DayFocus
    position: int
    exercises: list[DayExerciseRead]


class RoutineDetail(RoutineRead):
    days: list[DayRead]
