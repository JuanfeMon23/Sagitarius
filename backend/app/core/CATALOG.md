# Catálogo de reusables del backend

| Elemento | Props/firma | Usado por | Para qué sirve |
|---|---|---|---|
| `AppError`, `NotFoundError`, `ConflictError`, `UnprocessableError` | `(message, *, code=None, details=None)` | exercises, routines, sessions, progress | Errores de dominio que el núcleo traduce a `{code, message, details}` |
| `ErrorResponse`, `ERROR_RESPONSES` | modelo / dict para `responses=` | todos los routers | Documenta 404/409/422 en OpenAPI |
| `Page[ItemT]`, `PageParams` | `page`, `page_size`; `.offset` | exercises, sessions | Paginación genérica |
| `WeightKg`, `KilogramsTotal` | tipos anotados `Decimal` | routines, sessions, progress | Kilos validados / calculados, serializados como número JSON |
| `OrderRequest` | `ids: list[str]` | routines | Cuerpo de reordenar |
| `BaseRepository` | `get_or_raise`, `next_position`, `reorder`, `commit` | todos los repositories | Genéricos de consulta/escritura (reordenar con únicos diferibles) |
| `get_session` | dependencia FastAPI | todos | Una sesión async por request |
| `health_router`, `check_database`, `HealthRead`, `DatabaseUnavailableError` | `GET /api/v1/health`; `check_database(session)` | healthcheck de contenedores (infra) | Salud del API con `SELECT 1`; 503 `database_unavailable` si la BD no responde |
