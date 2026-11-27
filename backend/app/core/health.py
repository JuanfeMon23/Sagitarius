from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import DatabaseUnavailableError
from app.core.schemas import ERROR_RESPONSES_UNAVAILABLE, HealthRead

router = APIRouter(tags=["health"])


async def check_database(session: AsyncSession) -> HealthRead:
    """Cheap round trip to the database; independent of any seeded data."""
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError) as error:
        raise DatabaseUnavailableError(
            "La base de datos no está disponible",
            details={"reason": type(error).__name__},
        ) from error
    return HealthRead(status="ok", database="ok")


@router.get("/health", response_model=HealthRead, responses=ERROR_RESPONSES_UNAVAILABLE)
async def get_health(session: Annotated[AsyncSession, Depends(get_session)]) -> HealthRead:
    return await check_database(session)
