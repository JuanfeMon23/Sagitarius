import uuid

from fastapi import APIRouter, Response

from app.core.schemas import ERROR_RESPONSES, OrderRequest
from app.modules.routines.dependencies import RoutineControllerDep
from app.modules.routines.schemas import (
    DayCreate,
    DayExerciseCreate,
    DayExerciseRead,
    DayExerciseUpdate,
    DayRead,
    DayUpdate,
    RoutineCreate,
    RoutineDetail,
    RoutineRead,
    RoutineUpdate,
)

router = APIRouter(prefix="/routines", tags=["routines"], responses=ERROR_RESPONSES)


@router.get("", response_model=list[RoutineRead])
async def list_routines(controller: RoutineControllerDep, include_archived: bool = False):
    return await controller.list_routines(include_archived=include_archived)


@router.post("", response_model=RoutineRead, status_code=201)
async def create_routine(data: RoutineCreate, controller: RoutineControllerDep):
    return await controller.create_routine(data)


@router.get("/{routine_id}", response_model=RoutineDetail)
async def get_routine(routine_id: uuid.UUID, controller: RoutineControllerDep):
    return await controller.get_routine(routine_id)


@router.patch("/{routine_id}", response_model=RoutineRead)
async def update_routine(
    routine_id: uuid.UUID, data: RoutineUpdate, controller: RoutineControllerDep
):
    return await controller.update_routine(routine_id, data)


@router.delete("/{routine_id}", status_code=204)
async def delete_routine(routine_id: uuid.UUID, controller: RoutineControllerDep):
    await controller.delete_routine(routine_id)
    return Response(status_code=204)


@router.post("/{routine_id}/days", response_model=DayRead, status_code=201)
async def create_day(routine_id: uuid.UUID, data: DayCreate, controller: RoutineControllerDep):
    return await controller.create_day(routine_id, data)


@router.put("/{routine_id}/days/order", response_model=list[DayRead])
async def reorder_days(routine_id: uuid.UUID, data: OrderRequest, controller: RoutineControllerDep):
    return await controller.reorder_days(routine_id, data.ids)


@router.patch("/{routine_id}/days/{day_id}", response_model=DayRead)
async def update_day(
    routine_id: uuid.UUID, day_id: uuid.UUID, data: DayUpdate, controller: RoutineControllerDep
):
    return await controller.update_day(routine_id, day_id, data)


@router.delete("/{routine_id}/days/{day_id}", status_code=204)
async def delete_day(routine_id: uuid.UUID, day_id: uuid.UUID, controller: RoutineControllerDep):
    await controller.delete_day(routine_id, day_id)
    return Response(status_code=204)


@router.post(
    "/{routine_id}/days/{day_id}/exercises", response_model=DayExerciseRead, status_code=201
)
async def add_exercise_to_day(
    routine_id: uuid.UUID,
    day_id: uuid.UUID,
    data: DayExerciseCreate,
    controller: RoutineControllerDep,
):
    return await controller.add_exercise_to_day(routine_id, day_id, data)


@router.put("/{routine_id}/days/{day_id}/exercises/order", response_model=list[DayExerciseRead])
async def reorder_day_exercises(
    routine_id: uuid.UUID, day_id: uuid.UUID, data: OrderRequest, controller: RoutineControllerDep
):
    return await controller.reorder_day_exercises(routine_id, day_id, data.ids)


@router.patch(
    "/{routine_id}/days/{day_id}/exercises/{day_exercise_id}", response_model=DayExerciseRead
)
async def update_day_exercise(
    routine_id: uuid.UUID,
    day_id: uuid.UUID,
    day_exercise_id: uuid.UUID,
    data: DayExerciseUpdate,
    controller: RoutineControllerDep,
):
    return await controller.update_day_exercise(routine_id, day_id, day_exercise_id, data)


@router.delete("/{routine_id}/days/{day_id}/exercises/{day_exercise_id}", status_code=204)
async def remove_day_exercise(
    routine_id: uuid.UUID,
    day_id: uuid.UUID,
    day_exercise_id: uuid.UUID,
    controller: RoutineControllerDep,
):
    await controller.remove_day_exercise(routine_id, day_id, day_exercise_id)
    return Response(status_code=204)
