"""initial schema

Revision ID: efa183f92650
Revises:
Create Date: 2026-11-26 16:00:37.111637
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "efa183f92650"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_table(
        "exercises",
        sa.Column("name_es", sa.String(length=200), nullable=False),
        sa.Column("name_en", sa.String(length=200), nullable=False),
        sa.Column("slug", sa.String(length=200), nullable=False),
        sa.Column("region", sa.String(length=9), nullable=False),
        sa.Column(
            "primary_muscles",
            postgresql.ARRAY(sa.String(length=50)),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column(
            "secondary_muscles",
            postgresql.ARRAY(sa.String(length=50)),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column("equipment", sa.String(length=50), nullable=True),
        sa.Column("category", sa.String(length=50), nullable=True),
        sa.Column("level", sa.String(length=30), nullable=True),
        sa.Column(
            "instructions",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column(
            "images", postgresql.ARRAY(sa.Text()), server_default=sa.text("'{}'"), nullable=False
        ),
        sa.Column("source", sa.String(length=16), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "btrim(name_es) <> '' AND btrim(name_en) <> ''",
            name=op.f("ck_exercises_names_not_blank"),
        ),
        sa.CheckConstraint(
            "region IN ('upper', 'lower', 'core', 'full_body', 'cardio')",
            name=op.f("ck_exercises_region"),
        ),
        sa.CheckConstraint(
            "source IN ('free_exercise_db', 'custom')", name=op.f("ck_exercises_exercise_source")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_exercises")),
        sa.UniqueConstraint("slug", name=op.f("uq_exercises_slug")),
    )
    op.create_index("ix_exercises_equipment", "exercises", ["equipment"], unique=False)
    op.create_index(
        "ix_exercises_name_en_trgm",
        "exercises",
        ["name_en"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"name_en": "gin_trgm_ops"},
    )
    op.create_index(
        "ix_exercises_name_es_trgm",
        "exercises",
        ["name_es"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"name_es": "gin_trgm_ops"},
    )
    op.create_index("ix_exercises_region", "exercises", ["region"], unique=False)
    op.create_table(
        "routines",
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_archived", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_routines")),
    )
    op.create_index("ix_routines_is_archived", "routines", ["is_archived"], unique=False)
    op.create_table(
        "routine_days",
        sa.Column("routine_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("focus", sa.String(length=9), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["routine_id"],
            ["routines.id"],
            name=op.f("fk_routine_days_routine_id_routines"),
            ondelete="CASCADE",
        ),
        sa.CheckConstraint(
            "focus IN ('upper', 'lower', 'core', 'cardio', 'full_body')",
            name=op.f("ck_routine_days_day_focus"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_routine_days")),
        sa.UniqueConstraint(
            "routine_id",
            "position",
            deferrable=True,
            initially="DEFERRED",
            name="uq_routine_days_routine_id_position",
        ),
    )
    op.create_index("ix_routine_days_routine_id", "routine_days", ["routine_id"], unique=False)
    op.create_table(
        "routine_day_exercises",
        sa.Column("day_id", sa.UUID(), nullable=False),
        sa.Column("exercise_id", sa.UUID(), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("target_sets", sa.SmallInteger(), nullable=False),
        sa.Column("target_reps_min", sa.SmallInteger(), nullable=False),
        sa.Column("target_reps_max", sa.SmallInteger(), nullable=False),
        sa.Column("target_weight_kg", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("rest_seconds", sa.SmallInteger(), server_default=sa.text("90"), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "rest_seconds >= 0", name=op.f("ck_routine_day_exercises_rest_seconds_non_negative")
        ),
        sa.CheckConstraint(
            "target_reps_min <= target_reps_max",
            name=op.f("ck_routine_day_exercises_target_reps_range"),
        ),
        sa.CheckConstraint(
            "target_reps_min > 0", name=op.f("ck_routine_day_exercises_target_reps_min_positive")
        ),
        sa.CheckConstraint(
            "target_sets > 0", name=op.f("ck_routine_day_exercises_target_sets_positive")
        ),
        sa.CheckConstraint(
            "target_weight_kg IS NULL OR target_weight_kg >= 0",
            name=op.f("ck_routine_day_exercises_target_weight_non_negative"),
        ),
        sa.ForeignKeyConstraint(
            ["day_id"],
            ["routine_days.id"],
            name=op.f("fk_routine_day_exercises_day_id_routine_days"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["exercise_id"],
            ["exercises.id"],
            name=op.f("fk_routine_day_exercises_exercise_id_exercises"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_routine_day_exercises")),
        sa.UniqueConstraint(
            "day_id",
            "position",
            deferrable=True,
            initially="DEFERRED",
            name="uq_routine_day_exercises_day_id_position",
        ),
    )
    op.create_index(
        "ix_routine_day_exercises_day_id", "routine_day_exercises", ["day_id"], unique=False
    )
    op.create_index(
        "ix_routine_day_exercises_exercise_id",
        "routine_day_exercises",
        ["exercise_id"],
        unique=False,
    )
    op.create_table(
        "workout_sessions",
        sa.Column("routine_day_id", sa.UUID(), nullable=True),
        sa.Column("day_name", sa.String(length=120), nullable=False),
        sa.Column("day_focus", sa.String(length=9), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "status", sa.String(length=11), server_default=sa.text("'in_progress'"), nullable=False
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "finished_at IS NULL OR finished_at >= started_at",
            name=op.f("ck_workout_sessions_finished_after_started"),
        ),
        sa.ForeignKeyConstraint(
            ["routine_day_id"],
            ["routine_days.id"],
            name=op.f("fk_workout_sessions_routine_day_id_routine_days"),
            ondelete="SET NULL",
        ),
        sa.CheckConstraint(
            "day_focus IN ('upper', 'lower', 'core', 'cardio', 'full_body')",
            name=op.f("ck_workout_sessions_day_focus"),
        ),
        sa.CheckConstraint(
            "status IN ('in_progress', 'finished')", name=op.f("ck_workout_sessions_session_status")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_workout_sessions")),
    )
    op.create_index(
        "ix_workout_sessions_routine_day_id", "workout_sessions", ["routine_day_id"], unique=False
    )
    op.create_index(
        "ix_workout_sessions_started_at", "workout_sessions", ["started_at"], unique=False
    )
    op.create_index("ix_workout_sessions_status", "workout_sessions", ["status"], unique=False)
    op.create_index(
        "uq_workout_sessions_single_in_progress",
        "workout_sessions",
        ["status"],
        unique=True,
        postgresql_where=sa.text("status = 'in_progress'"),
    )
    op.create_table(
        "session_exercises",
        sa.Column("session_id", sa.UUID(), nullable=False),
        sa.Column("exercise_id", sa.UUID(), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["exercise_id"],
            ["exercises.id"],
            name=op.f("fk_session_exercises_exercise_id_exercises"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["session_id"],
            ["workout_sessions.id"],
            name=op.f("fk_session_exercises_session_id_workout_sessions"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_session_exercises")),
        sa.UniqueConstraint(
            "session_id",
            "position",
            deferrable=True,
            initially="DEFERRED",
            name="uq_session_exercises_session_id_position",
        ),
    )
    op.create_index(
        "ix_session_exercises_exercise_id", "session_exercises", ["exercise_id"], unique=False
    )
    op.create_index(
        "ix_session_exercises_session_id", "session_exercises", ["session_id"], unique=False
    )
    op.create_table(
        "set_logs",
        sa.Column("session_exercise_id", sa.UUID(), nullable=False),
        sa.Column("set_number", sa.SmallInteger(), nullable=False),
        sa.Column("reps", sa.SmallInteger(), nullable=False),
        sa.Column("weight_kg", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("feeling", sa.String(length=10), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column(
            "logged_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column("id", sa.UUID(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("reps > 0", name=op.f("ck_set_logs_reps_positive")),
        sa.CheckConstraint("set_number > 0", name=op.f("ck_set_logs_set_number_positive")),
        sa.CheckConstraint("weight_kg >= 0", name=op.f("ck_set_logs_weight_kg_non_negative")),
        sa.ForeignKeyConstraint(
            ["session_exercise_id"],
            ["session_exercises.id"],
            name=op.f("fk_set_logs_session_exercise_id_session_exercises"),
            ondelete="CASCADE",
        ),
        sa.CheckConstraint(
            "feeling IN ('muy_debil', 'debil', 'normal', 'pesado', 'muy_pesado')",
            name=op.f("ck_set_logs_feeling"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_set_logs")),
        sa.UniqueConstraint(
            "session_exercise_id",
            "set_number",
            deferrable=True,
            initially="DEFERRED",
            name="uq_set_logs_session_exercise_id_set_number",
        ),
    )
    op.create_index("ix_set_logs_logged_at", "set_logs", ["logged_at"], unique=False)
    op.create_index(
        "ix_set_logs_session_exercise_id", "set_logs", ["session_exercise_id"], unique=False
    )


def downgrade() -> None:
    op.drop_table("set_logs")
    op.drop_table("session_exercises")
    op.drop_table("workout_sessions")
    op.drop_table("routine_day_exercises")
    op.drop_table("routine_days")
    op.drop_table("routines")
    op.drop_table("exercises")
