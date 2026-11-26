import uuid
from typing import Annotated

from fastapi import APIRouter, Query

from app.core.schemas import ERROR_RESPONSES, Page, PageParams
from app.modules.exercises.dependencies import ExerciseControllerDep
from app.modules.exercises.region_mapping import Region
from app.modules.exercises.schemas import ExerciseCreate, ExerciseRead, ExerciseSummary
from app.modules.routines import DayFocus

router = APIRouter(prefix="/exercises", tags=["exercises"], responses=ERROR_RESPONSES)


@router.get("", response_model=Page[ExerciseSummary])
async def list_exercises(
    controller: ExerciseControllerDep,
    pagination: Annotated[PageParams, Query()],
    q: str | None = None,
    region: Region | None = None,
    equipment: str | None = None,
    focus: DayFocus | None = None,
):
    return await controller.list_exercises(
        query=q, region=region, equipment=equipment, focus=focus, pagination=pagination
    )


@router.get("/{exercise_id}", response_model=ExerciseRead)
async def get_exercise(exercise_id: uuid.UUID, controller: ExerciseControllerDep):
    return await controller.get_exercise(exercise_id)


@router.post("", response_model=ExerciseRead, status_code=201)
async def create_exercise(data: ExerciseCreate, controller: ExerciseControllerDep):
    return await controller.create_custom_exercise(data)
