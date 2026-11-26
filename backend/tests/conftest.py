import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.core.config import get_settings
from app.core.database import get_session
from app.core.db import registry  # noqa: F401
from app.core.db.base import Base
from app.main import app
from app.modules.exercises.models import Exercise, ExerciseSource
from app.modules.exercises.region_mapping import Region


@pytest.fixture(scope="session")
async def api_engine():
    test_database_url = get_settings().test_database_url
    assert test_database_url, "TEST_DATABASE_URL is required for API tests"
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
async def db_connection(api_engine):
    """One connection per test inside an outer transaction that is always rolled back."""
    async with api_engine.connect() as connection:
        transaction = await connection.begin()
        yield connection
        await transaction.rollback()


def open_session(connection) -> AsyncSession:
    return AsyncSession(
        bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False
    )


@pytest.fixture
async def db_session(db_connection):
    async with open_session(db_connection) as session:
        yield session


@pytest.fixture
async def client(db_connection):
    async def override_get_session():
        async with open_session(db_connection) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
    app.dependency_overrides.clear()


@pytest.fixture
def create_exercise(db_session):
    async def build(
        name_es: str,
        region: Region = Region.UPPER,
        name_en: str | None = None,
        equipment: str | None = "barbell",
        is_active: bool = True,
    ) -> Exercise:
        exercise = Exercise(
            name_es=name_es,
            name_en=name_en or name_es,
            slug=f"test-{name_es.lower().replace(' ', '-')}-{region.value}",
            region=region,
            equipment=equipment,
            source=ExerciseSource.CUSTOM,
            is_active=is_active,
        )
        db_session.add(exercise)
        await db_session.commit()
        return exercise

    return build


@pytest.fixture
def api(client):
    """Small helpers over the HTTP client for building routines and sessions in tests."""

    class Api:
        async def create_routine(self, name: str = "Rutina de prueba") -> dict:
            response = await client.post("/api/v1/routines", json={"name": name})
            assert response.status_code == 201, response.text
            return response.json()

        async def create_day(self, routine_id: str, name: str, focus: str) -> dict:
            response = await client.post(
                f"/api/v1/routines/{routine_id}/days", json={"name": name, "focus": focus}
            )
            assert response.status_code == 201, response.text
            return response.json()

        async def add_exercise_to_day(self, routine_id: str, day_id: str, exercise_id, **targets):
            payload = {
                "exercise_id": str(exercise_id),
                "target_sets": 3,
                "target_reps_min": 8,
                "target_reps_max": 12,
                **targets,
            }
            return await client.post(
                f"/api/v1/routines/{routine_id}/days/{day_id}/exercises", json=payload
            )

        async def build_leg_day(self, exercise) -> dict:
            """Routine with a lower day holding one exercise; returns routine and day ids."""
            routine = await self.create_routine()
            day = await self.create_day(routine["id"], "Pierna", "lower")
            response = await self.add_exercise_to_day(routine["id"], day["id"], exercise.id)
            assert response.status_code == 201, response.text
            return {"routine_id": routine["id"], "day_id": day["id"]}

        async def start_session(self, routine_day_id: str):
            return await client.post("/api/v1/sessions", json={"routine_day_id": routine_day_id})

        async def start_session_and_get_first_exercise(self, routine_day_id: str) -> tuple:
            response = await self.start_session(routine_day_id)
            assert response.status_code == 201, response.text
            session = response.json()
            return session, session["exercises"][0]["id"]

        async def log_set(self, session_id: str, session_exercise_id: str, **fields):
            payload = {
                "session_exercise_id": session_exercise_id,
                "reps": 10,
                "weight_kg": 50,
                "feeling": "normal",
                **fields,
            }
            return await client.post(f"/api/v1/sessions/{session_id}/sets", json=payload)

    return Api()
