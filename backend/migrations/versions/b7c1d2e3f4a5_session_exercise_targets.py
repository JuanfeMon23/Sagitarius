"""session exercise targets

Adds a per-session copy (template) of the day plan targets to session_exercises and
backfills existing rows from the current plan.

Revision ID: b7c1d2e3f4a5
Revises: efa183f92650
Create Date: 2026-11-26 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b7c1d2e3f4a5"
down_revision: str | None = "efa183f92650"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

BACKFILL_SQL = """
UPDATE session_exercises AS session_exercise
SET target_sets = plan.target_sets,
    target_reps_min = plan.target_reps_min,
    target_reps_max = plan.target_reps_max,
    target_weight_kg = plan.target_weight_kg,
    rest_seconds = plan.rest_seconds,
    notes = plan.notes
FROM workout_sessions AS workout_session
JOIN routine_day_exercises AS plan ON plan.day_id = workout_session.routine_day_id
WHERE workout_session.id = session_exercise.session_id
  AND plan.exercise_id = session_exercise.exercise_id
"""

CHECKS = {
    "target_sets_positive": "target_sets IS NULL OR target_sets > 0",
    "target_reps_min_positive": "target_reps_min IS NULL OR target_reps_min > 0",
    "target_reps_range": (
        "target_reps_min IS NULL OR target_reps_max IS NULL OR target_reps_min <= target_reps_max"
    ),
    "target_weight_non_negative": "target_weight_kg IS NULL OR target_weight_kg >= 0",
    "rest_seconds_non_negative": "rest_seconds IS NULL OR rest_seconds >= 0",
}


def upgrade() -> None:
    op.add_column("session_exercises", sa.Column("target_sets", sa.SmallInteger(), nullable=True))
    op.add_column(
        "session_exercises", sa.Column("target_reps_min", sa.SmallInteger(), nullable=True)
    )
    op.add_column(
        "session_exercises", sa.Column("target_reps_max", sa.SmallInteger(), nullable=True)
    )
    op.add_column(
        "session_exercises",
        sa.Column("target_weight_kg", sa.Numeric(precision=6, scale=2), nullable=True),
    )
    op.add_column("session_exercises", sa.Column("rest_seconds", sa.SmallInteger(), nullable=True))
    op.add_column("session_exercises", sa.Column("notes", sa.Text(), nullable=True))
    op.execute(BACKFILL_SQL)
    for name, condition in CHECKS.items():
        op.create_check_constraint(
            op.f(f"ck_session_exercises_{name}"), "session_exercises", condition
        )


def downgrade() -> None:
    for name in CHECKS:
        op.drop_constraint(op.f(f"ck_session_exercises_{name}"), "session_exercises", type_="check")
    for column in (
        "notes",
        "rest_seconds",
        "target_weight_kg",
        "target_reps_max",
        "target_reps_min",
        "target_sets",
    ):
        op.drop_column("session_exercises", column)
