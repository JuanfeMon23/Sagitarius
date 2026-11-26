import uuid

from fastapi import APIRouter

from app.core.schemas import ERROR_RESPONSES
from app.modules.progress.dependencies import ProgressControllerDep
from app.modules.progress.schemas import (
    DayProgressRead,
    DayTemplateRead,
    ExerciseProgressRead,
    LastTimeRead,
)

router = APIRouter(prefix="/progress", tags=["progress"], responses=ERROR_RESPONSES)


@router.get("/exercises/{exercise_id}", response_model=ExerciseProgressRead)
async def get_exercise_progress(exercise_id: uuid.UUID, controller: ProgressControllerDep):
    return await controller.get_exercise_progress(exercise_id)


@router.get("/exercises/{exercise_id}/last", response_model=LastTimeRead)
async def get_last_time(exercise_id: uuid.UUID, controller: ProgressControllerDep):
    return await controller.get_last_time(exercise_id)


@router.get("/days/{routine_day_id}", response_model=DayProgressRead)
async def get_day_progress(routine_day_id: uuid.UUID, controller: ProgressControllerDep):
    return await controller.get_day_progress(routine_day_id)


template_router = APIRouter(prefix="/routines", tags=["routines"], responses=ERROR_RESPONSES)


@template_router.get("/{routine_id}/days/{day_id}/template", response_model=DayTemplateRead)
async def get_day_template(
    routine_id: uuid.UUID, day_id: uuid.UUID, controller: ProgressControllerDep
):
    return await controller.get_day_template(routine_id, day_id)
