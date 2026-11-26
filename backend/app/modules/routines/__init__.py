"""Public interface of the routines module (imported by exercises, sessions and progress)."""

from app.modules.routines.compatibility import compatible_regions, is_exercise_compatible
from app.modules.routines.exceptions import ExerciseNotCompatibleError
from app.modules.routines.models import DayFocus, RoutineDay, RoutineDayExercise

__all__ = [
    "DayFocus",
    "ExerciseNotCompatibleError",
    "RoutineDay",
    "RoutineDayExercise",
    "compatible_regions",
    "is_exercise_compatible",
]
