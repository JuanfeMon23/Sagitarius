from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.sessions.controller import SessionController
from app.modules.sessions.repository import SessionRepository


def get_session_controller(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SessionController:
    return SessionController(SessionRepository(session))


SessionControllerDep = Annotated[SessionController, Depends(get_session_controller)]
