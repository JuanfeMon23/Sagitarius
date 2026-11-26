from app.core.exceptions import UnprocessableError


class ExerciseNotCompatibleError(UnprocessableError):
    code = "exercise_not_compatible"

    def __init__(self, message: str = "Este ejercicio no corresponde al enfoque del día"):
        super().__init__(message)
