import uuid
from typing import Annotated

from fastapi import APIRouter, Query, Response

from app.core.schemas import ERROR_RESPONSES, Page, PageParams
from app.modules.sessions.dependencies import SessionControllerDep
from app.modules.sessions.schemas import (
    SessionCreate,
    SessionDetail,
    SessionExerciseCreate,
    SessionExerciseRead,
    SessionExerciseTargetsInput,
    SessionLogCreate,
    SessionLogUpdate,
    SessionSummary,
    SetCreate,
    SetRead,
    SetUpdate,
)

router = APIRouter(prefix="/sessions", tags=["sessions"], responses=ERROR_RESPONSES)
sets_router = APIRouter(prefix="/sets", tags=["sessions"], responses=ERROR_RESPONSES)


@router.post("", response_model=SessionDetail, status_code=201)
async def start_session(data: SessionCreate, controller: SessionControllerDep):
    return await controller.start_session(data)


@router.post("/log", response_model=SessionDetail, status_code=201)
async def log_session(data: SessionLogCreate, controller: SessionControllerDep):
    return await controller.log_session(data)


@router.get("", response_model=Page[SessionSummary])
async def list_history(
    controller: SessionControllerDep, pagination: Annotated[PageParams, Query()]
):
    return await controller.list_history(pagination)


@router.get("/active", response_model=SessionDetail)
async def get_active_session(controller: SessionControllerDep):
    return await controller.get_active_session()


@router.get("/{session_id}", response_model=SessionDetail)
async def get_session(session_id: uuid.UUID, controller: SessionControllerDep):
    return await controller.get_session(session_id)


@router.put("/{session_id}/log", response_model=SessionDetail)
async def replace_log(
    session_id: uuid.UUID, data: SessionLogUpdate, controller: SessionControllerDep
):
    return await controller.replace_log(session_id, data)


@router.post("/{session_id}/finish", response_model=SessionDetail)
async def finish_session(session_id: uuid.UUID, controller: SessionControllerDep):
    return await controller.finish_session(session_id)


@router.post("/{session_id}/exercises", response_model=SessionExerciseRead, status_code=201)
async def add_exercise(
    session_id: uuid.UUID, data: SessionExerciseCreate, controller: SessionControllerDep
):
    return await controller.add_exercise(session_id, data)


@router.patch("/{session_id}/exercises/{session_exercise_id}", response_model=SessionExerciseRead)
async def update_exercise_targets(
    session_id: uuid.UUID,
    session_exercise_id: uuid.UUID,
    data: SessionExerciseTargetsInput,
    controller: SessionControllerDep,
):
    return await controller.update_exercise_targets(session_id, session_exercise_id, data)


@router.delete("/{session_id}/exercises/{session_exercise_id}", status_code=204)
async def skip_exercise(
    session_id: uuid.UUID, session_exercise_id: uuid.UUID, controller: SessionControllerDep
):
    await controller.skip_exercise(session_id, session_exercise_id)
    return Response(status_code=204)


@router.post("/{session_id}/sets", response_model=SetRead, status_code=201)
async def log_set(session_id: uuid.UUID, data: SetCreate, controller: SessionControllerDep):
    return await controller.log_set(session_id, data)


@sets_router.patch("/{set_id}", response_model=SetRead)
async def update_set(set_id: uuid.UUID, data: SetUpdate, controller: SessionControllerDep):
    return await controller.update_set(set_id, data)


@sets_router.delete("/{set_id}", status_code=204)
async def delete_set(set_id: uuid.UUID, controller: SessionControllerDep):
    await controller.delete_set(set_id)
    return Response(status_code=204)
