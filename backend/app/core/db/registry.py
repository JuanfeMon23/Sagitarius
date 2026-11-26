"""Imports every models module so Base.metadata is complete (Alembic, tests, seeds)."""

from app.modules.exercises import models as exercises_models
from app.modules.routines import models as routines_models
from app.modules.sessions import models as sessions_models

__all__ = ["exercises_models", "routines_models", "sessions_models"]
