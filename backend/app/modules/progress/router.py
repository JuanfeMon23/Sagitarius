import uuid

from fastapi import APIRouter

from app.core.schemas import ERROR_RESPONSES
from app.modules.progress.dependencies import ProgressControllerDep
from app.modules.progress.schemas import DayProgressRead, ExerciseProgressRead, LastTimeRead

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
