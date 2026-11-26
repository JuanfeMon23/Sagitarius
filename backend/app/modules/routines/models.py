import uuid
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.core.db.mixins import Timestamps, UUIDv7PK
from app.core.db.types import str_enum


class DayFocus(StrEnum):
    UPPER = "upper"
    LOWER = "lower"
    CORE = "core"
    CARDIO = "cardio"
    FULL_BODY = "full_body"


class Routine(UUIDv7PK, Timestamps, Base):
    __tablename__ = "routines"
    __table_args__ = (Index("ix_routines_is_archived", "is_archived"),)

    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)
    is_archived: Mapped[bool] = mapped_column(server_default=text("false"))


class RoutineDay(UUIDv7PK, Timestamps, Base):
    __tablename__ = "routine_days"
    __table_args__ = (
        Index("ix_routine_days_routine_id", "routine_id"),
        # Deferred so reordering can swap positions inside one transaction.
        UniqueConstraint(
            "routine_id",
            "position",
            name="uq_routine_days_routine_id_position",
            deferrable=True,
            initially="DEFERRED",
        ),
    )

    routine_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("routines.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(120))
    focus: Mapped[DayFocus] = mapped_column(str_enum(DayFocus, "day_focus"))
    position: Mapped[int] = mapped_column(SmallInteger)


class RoutineDayExercise(UUIDv7PK, Timestamps, Base):
    __tablename__ = "routine_day_exercises"
    __table_args__ = (
        Index("ix_routine_day_exercises_day_id", "day_id"),
        Index("ix_routine_day_exercises_exercise_id", "exercise_id"),
        UniqueConstraint(
            "day_id",
            "position",
            name="uq_routine_day_exercises_day_id_position",
            deferrable=True,
            initially="DEFERRED",
        ),
        CheckConstraint("target_sets > 0", name="target_sets_positive"),
        CheckConstraint("target_reps_min > 0", name="target_reps_min_positive"),
        CheckConstraint("target_reps_min <= target_reps_max", name="target_reps_range"),
        CheckConstraint(
            "target_weight_kg IS NULL OR target_weight_kg >= 0", name="target_weight_non_negative"
        ),
        CheckConstraint("rest_seconds >= 0", name="rest_seconds_non_negative"),
    )

    day_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("routine_days.id", ondelete="CASCADE")
    )
    exercise_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("exercises.id", ondelete="RESTRICT")
    )
    position: Mapped[int] = mapped_column(SmallInteger)
    target_sets: Mapped[int] = mapped_column(SmallInteger)
    target_reps_min: Mapped[int] = mapped_column(SmallInteger)
    target_reps_max: Mapped[int] = mapped_column(SmallInteger)
    target_weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    rest_seconds: Mapped[int] = mapped_column(SmallInteger, server_default=text("90"))
    notes: Mapped[str | None] = mapped_column(Text)
