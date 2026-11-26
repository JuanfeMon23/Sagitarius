from app.core.exceptions import ConflictError


class ActiveSessionExistsError(ConflictError):
    code = "active_session_exists"

    def __init__(self):
        super().__init__("Ya hay una sesión activa; termínala antes de iniciar otra")


class SessionNotInProgressError(ConflictError):
    code = "session_not_in_progress"

    def __init__(self):
        super().__init__("La sesión ya terminó y no se puede modificar")


class SessionNotFinishedError(ConflictError):
    code = "session_not_finished"

    def __init__(self):
        super().__init__("La sesión sigue en curso; termínala antes de corregir su registro")
