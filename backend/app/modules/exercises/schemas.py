import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.exercises.models import ExerciseSource
from app.modules.exercises.region_mapping import Region


class ExerciseSummary(BaseModel):
    """Light exercise shape embedded in routines, sessions and progress."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name_es: str
    name_en: str
    region: Region
    equipment: str | None
    primary_muscles: list[str]
    images: list[str]


class ExerciseRead(ExerciseSummary):
    slug: str
    secondary_muscles: list[str]
    category: str | None
    level: str | None
    instructions: list[str]
    source: ExerciseSource
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ExerciseCreate(BaseModel):
    name_es: str = Field(max_length=200)
    name_en: str | None = Field(default=None, max_length=200)
    region: Region | None = None
    primary_muscles: list[str] = []
    secondary_muscles: list[str] = []
    equipment: str | None = Field(default=None, max_length=50)
    category: str | None = Field(default=None, max_length=50)
    level: str | None = Field(default=None, max_length=30)
    instructions: list[str] = []

    @field_validator("name_es", "name_en")
    @classmethod
    def strip_and_require_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("El nombre no puede estar vacío")
        return stripped
