from enum import StrEnum

from sqlalchemy import CheckConstraint, Index, String, Text, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.core.db.mixins import Timestamps, UUIDv7PK
from app.core.db.types import str_enum
from app.modules.exercises.region_mapping import Region


class ExerciseSource(StrEnum):
    FREE_EXERCISE_DB = "free_exercise_db"
    CUSTOM = "custom"


class Exercise(UUIDv7PK, Timestamps, Base):
    __tablename__ = "exercises"
    __table_args__ = (
        Index("ix_exercises_region", "region"),
        Index(
            "ix_exercises_name_es_trgm",
            "name_es",
            postgresql_using="gin",
            postgresql_ops={"name_es": "gin_trgm_ops"},
        ),
        Index(
            "ix_exercises_name_en_trgm",
            "name_en",
            postgresql_using="gin",
            postgresql_ops={"name_en": "gin_trgm_ops"},
        ),
        Index("ix_exercises_equipment", "equipment"),
        CheckConstraint("btrim(name_es) <> '' AND btrim(name_en) <> ''", name="names_not_blank"),
    )

    name_es: Mapped[str] = mapped_column(String(200))
    name_en: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(200), unique=True)
    region: Mapped[Region] = mapped_column(str_enum(Region, "region"))
    primary_muscles: Mapped[list[str]] = mapped_column(
        ARRAY(String(50)), server_default=text("'{}'")
    )
    secondary_muscles: Mapped[list[str]] = mapped_column(
        ARRAY(String(50)), server_default=text("'{}'")
    )
    equipment: Mapped[str | None] = mapped_column(String(50))
    category: Mapped[str | None] = mapped_column(String(50))
    level: Mapped[str | None] = mapped_column(String(30))
    instructions: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    images: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    source: Mapped[ExerciseSource] = mapped_column(str_enum(ExerciseSource, "exercise_source"))
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))
