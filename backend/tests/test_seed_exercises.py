import pytest
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings
from app.core.db import registry  # noqa: F401
from app.core.db.base import Base
from app.core.db.seeds.exercises import (
    DATASET_COMMIT,
    load_dataset,
    seed_exercises,
)
from app.modules.exercises.models import Exercise, ExerciseSource
from app.modules.exercises.region_mapping import Region


@pytest.fixture(scope="session")
async def engine():
    test_database_url = get_settings().test_database_url
    assert test_database_url, "TEST_DATABASE_URL is required for seed tests"
    test_engine = create_async_engine(test_database_url)
    async with test_engine.begin() as connection:
        await connection.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    yield test_engine
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest.fixture
async def connection(engine):
    async with engine.connect() as test_connection:
        transaction = await test_connection.begin()
        yield test_connection
        await transaction.rollback()


async def count_exercises(connection) -> int:
    return await connection.scalar(select(func.count()).select_from(Exercise))


async def test_seed_inserts_every_dataset_exercise(connection):
    await connection.run_sync(seed_exercises)

    assert await count_exercises(connection) == len(load_dataset())


async def test_seed_twice_does_not_duplicate(connection):
    await connection.run_sync(seed_exercises)
    first_count = await count_exercises(connection)

    await connection.run_sync(seed_exercises)

    assert await count_exercises(connection) == first_count
    distinct_slugs = await connection.scalar(select(func.count(func.distinct(Exercise.slug))))
    assert distinct_slugs == first_count


async def test_every_exercise_has_spanish_name_and_region(connection):
    await connection.run_sync(seed_exercises)

    without_spanish_name = await connection.scalar(
        select(func.count()).select_from(Exercise).where(func.btrim(Exercise.name_es) == "")
    )
    without_region = await connection.scalar(
        select(func.count()).select_from(Exercise).where(Exercise.region.is_(None))
    )
    regions = set(await connection.scalars(select(Exercise.region).distinct()))
    assert without_spanish_name == 0
    assert without_region == 0
    assert regions <= set(Region)


async def test_english_name_is_kept_as_alias_and_differs_from_spanish(connection):
    await connection.run_sync(seed_exercises)

    row = (
        await connection.execute(
            select(Exercise.name_es, Exercise.name_en, Exercise.region).where(
                Exercise.slug == "barbell-squat"
            )
        )
    ).one()
    assert row.name_en == "Barbell Squat"
    assert row.name_es == "Sentadilla trasera"
    assert row.region == Region.LOWER


async def test_images_point_to_the_pinned_commit(connection):
    await connection.run_sync(seed_exercises)

    images = await connection.scalar(select(Exercise.images).where(Exercise.slug == "plank"))
    assert images
    assert all(DATASET_COMMIT in image_url for image_url in images)
    assert all(image_url.startswith("https://raw.githubusercontent.com/") for image_url in images)


async def test_seed_refreshes_dataset_rows_without_touching_custom_exercises(connection):
    await connection.run_sync(seed_exercises)
    await connection.execute(
        Exercise.__table__.insert().values(
            name_es="Mi ejercicio",
            name_en="My exercise",
            slug="my-exercise",
            region=Region.CORE,
            source=ExerciseSource.CUSTOM,
        )
    )
    await connection.execute(
        Exercise.__table__.update().where(Exercise.slug == "plank").values(name_es="Edited")
    )

    await connection.run_sync(seed_exercises)

    custom_name = await connection.scalar(
        select(Exercise.name_es).where(Exercise.slug == "my-exercise")
    )
    plank_name = await connection.scalar(select(Exercise.name_es).where(Exercise.slug == "plank"))
    assert custom_name == "Mi ejercicio"
    assert plank_name == "Plancha"
