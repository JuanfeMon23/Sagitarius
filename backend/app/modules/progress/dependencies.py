from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.progress.controller import ProgressController
from app.modules.progress.repository import ProgressRepository


def get_progress_controller(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ProgressController:
    return ProgressController(ProgressRepository(session))


ProgressControllerDep = Annotated[ProgressController, Depends(get_progress_controller)]
