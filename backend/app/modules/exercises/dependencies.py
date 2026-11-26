from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.exercises.controller import ExerciseController
from app.modules.exercises.repository import ExerciseRepository


def get_exercise_controller(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ExerciseController:
    return ExerciseController(ExerciseRepository(session))


ExerciseControllerDep = Annotated[ExerciseController, Depends(get_exercise_controller)]
