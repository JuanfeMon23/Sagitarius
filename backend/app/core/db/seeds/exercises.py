"""Idempotent seed of the exercise catalog from free-exercise-db (Unlicense) at a pinned commit."""

import json
import re
from pathlib import Path

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Connection

from app.modules.exercises.models import Exercise, ExerciseSource
from app.modules.exercises.region_mapping import map_region

SEEDS_DIRECTORY = Path(__file__).parent
DATASET_REPOSITORY = "yuhonas/free-exercise-db"
# dist/exercises.json was downloaded at exactly this commit and versioned as free_exercise_db.json.
DATASET_COMMIT = "f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5"
IMAGE_BASE_URL = (
    f"https://raw.githubusercontent.com/{DATASET_REPOSITORY}/{DATASET_COMMIT}/exercises/"
)


def load_dataset() -> list[dict]:
    with open(SEEDS_DIRECTORY / "free_exercise_db.json", encoding="utf-8") as dataset_file:
        return json.load(dataset_file)


def load_spanish_names() -> dict[str, str]:
    with open(SEEDS_DIRECTORY / "exercise_names_es.json", encoding="utf-8") as names_file:
        return json.load(names_file)


def build_slug(dataset_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", dataset_id.lower()).strip("-")


def build_exercise_row(entry: dict, spanish_names: dict[str, str]) -> dict:
    spanish_name = spanish_names.get(entry["id"], "").strip()
    if not spanish_name:
        raise ValueError(f"Missing Spanish name for exercise {entry['id']!r}")
    return {
        "slug": build_slug(entry["id"]),
        "name_es": spanish_name,
        "name_en": entry["name"],
        "region": map_region(entry["primaryMuscles"], entry.get("category")),
        "primary_muscles": entry["primaryMuscles"],
        "secondary_muscles": entry["secondaryMuscles"],
        "equipment": entry.get("equipment"),
        "category": entry.get("category"),
        "level": entry.get("level"),
        "instructions": entry["instructions"],
        "images": [IMAGE_BASE_URL + image_path for image_path in entry["images"]],
        "source": ExerciseSource.FREE_EXERCISE_DB,
    }


def seed_exercises(connection: Connection) -> int:
    """Upsert the catalog by slug; custom exercises are never overwritten. Returns row count."""
    spanish_names = load_spanish_names()
    rows = [build_exercise_row(entry, spanish_names) for entry in load_dataset()]
    statement = insert(Exercise)
    update_columns = {
        column_name: statement.excluded[column_name]
        for column_name in rows[0]
        if column_name != "slug"
    }
    update_columns["updated_at"] = func.now()
    connection.execute(
        statement.on_conflict_do_update(
            index_elements=[Exercise.slug],
            set_=update_columns,
            where=Exercise.source == ExerciseSource.FREE_EXERCISE_DB,
        ),
        rows,
    )
    return len(rows)
