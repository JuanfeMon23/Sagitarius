import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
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
from app.modules.routines.models import DayFocus


class SessionStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


class Feeling(StrEnum):
    MUY_DEBIL = "muy_debil"
    DEBIL = "debil"
    NORMAL = "normal"
    PESADO = "pesado"
    MUY_PESADO = "muy_pesado"


class WorkoutSession(UUIDv7PK, Timestamps, Base):
    """A training session.

    routine_day_id is SET NULL when the day is deleted: history survives. day_name and
    day_focus are snapshots copied from the day at start so a finished session stays readable.
    """

    __tablename__ = "workout_sessions"
    __table_args__ = (
        Index("ix_workout_sessions_routine_day_id", "routine_day_id"),
        Index("ix_workout_sessions_started_at", "started_at"),
        Index("ix_workout_sessions_status", "status"),
        Index(
            "uq_workout_sessions_single_in_progress",
            "status",
            unique=True,
            postgresql_where=text("status = 'in_progress'"),
        ),
        CheckConstraint(
            "finished_at IS NULL OR finished_at >= started_at", name="finished_after_started"
        ),
    )

    routine_day_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("routine_days.id", ondelete="SET NULL")
    )
    day_name: Mapped[str] = mapped_column(String(120))
    day_focus: Mapped[DayFocus] = mapped_column(str_enum(DayFocus, "day_focus"))
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[SessionStatus] = mapped_column(
        str_enum(SessionStatus, "session_status"),
        server_default=text("'in_progress'"),
    )
    notes: Mapped[str | None] = mapped_column(Text)


class SessionExercise(UUIDv7PK, Timestamps, Base):
    """An exercise of a session with its own editable copy (template) of the day plan targets.

    Target columns are NULL for exercises added on the fly or without a plan.
    """

    __tablename__ = "session_exercises"
    __table_args__ = (
        Index("ix_session_exercises_session_id", "session_id"),
        Index("ix_session_exercises_exercise_id", "exercise_id"),
        UniqueConstraint(
            "session_id",
            "position",
            name="uq_session_exercises_session_id_position",
            deferrable=True,
            initially="DEFERRED",
        ),
        CheckConstraint("target_sets IS NULL OR target_sets > 0", name="target_sets_positive"),
        CheckConstraint(
            "target_reps_min IS NULL OR target_reps_min > 0", name="target_reps_min_positive"
        ),
        CheckConstraint(
            "target_reps_min IS NULL OR target_reps_max IS NULL "
            "OR target_reps_min <= target_reps_max",
            name="target_reps_range",
        ),
        CheckConstraint(
            "target_weight_kg IS NULL OR target_weight_kg >= 0", name="target_weight_non_negative"
        ),
        CheckConstraint(
            "rest_seconds IS NULL OR rest_seconds >= 0", name="rest_seconds_non_negative"
        ),
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workout_sessions.id", ondelete="CASCADE")
    )
    exercise_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("exercises.id", ondelete="RESTRICT")
    )
    position: Mapped[int] = mapped_column(SmallInteger)
    target_sets: Mapped[int | None] = mapped_column(SmallInteger)
    target_reps_min: Mapped[int | None] = mapped_column(SmallInteger)
    target_reps_max: Mapped[int | None] = mapped_column(SmallInteger)
    target_weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    rest_seconds: Mapped[int | None] = mapped_column(SmallInteger)
    notes: Mapped[str | None] = mapped_column(Text)


class SetLog(UUIDv7PK, Timestamps, Base):
    __tablename__ = "set_logs"
    __table_args__ = (
        Index("ix_set_logs_session_exercise_id", "session_exercise_id"),
        Index("ix_set_logs_logged_at", "logged_at"),
        UniqueConstraint(
            "session_exercise_id",
            "set_number",
            name="uq_set_logs_session_exercise_id_set_number",
            deferrable=True,
            initially="DEFERRED",
        ),
        CheckConstraint("set_number > 0", name="set_number_positive"),
        CheckConstraint("reps > 0", name="reps_positive"),
        CheckConstraint("weight_kg >= 0", name="weight_kg_non_negative"),
    )

    session_exercise_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("session_exercises.id", ondelete="CASCADE")
    )
    set_number: Mapped[int] = mapped_column(SmallInteger)
    reps: Mapped[int] = mapped_column(SmallInteger)
    weight_kg: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    feeling: Mapped[Feeling] = mapped_column(str_enum(Feeling, "feeling"))
    comment: Mapped[str | None] = mapped_column(Text)
    logged_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )
