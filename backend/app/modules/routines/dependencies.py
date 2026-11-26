from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.routines.controller import RoutineController
from app.modules.routines.repository import RoutineRepository


def get_routine_controller(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RoutineController:
    return RoutineController(RoutineRepository(session))


RoutineControllerDep = Annotated[RoutineController, Depends(get_routine_controller)]
