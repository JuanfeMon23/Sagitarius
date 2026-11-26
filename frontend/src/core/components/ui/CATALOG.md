# Catálogo del núcleo (frontend)

Los componentes base salen de Virgo; aquí solo viven los compuestos que usan 2+ features.

| Elemento | Props/firma | Usado por | Para qué sirve |
|---|---|---|---|
| `<UiQueryBoundary>` | `isPending`, `error`, `onRetry?`, `children` | exercises, routines, training, progress | Spinner / alerta con `toUserMessage` / contenido |
| `<UiExerciseCard>` | `exercise: ExerciseSummary`, `trailing?` | exercises, routines | Imagen, nombre, región y equipo de un ejercicio |
| `<UiExercisePicker>` | `focus`, `onSelect` | routines (re-export `ExercisePicker`), training | Búsqueda de ejercicios compatibles con el enfoque del día (`GET /exercises?focus=`) |
| `<UiPagination>` | `page`, `pageSize`, `total`, `onPageChange` | exercises, progress | Anterior/Siguiente con «Página x de y» |
| `useDebouncedValue(value, ms)` | hook | exercises, routines | Debounce de búsquedas (300 ms) |
| `toUserMessage(error)` | util | todos | Mensaje de la API para el usuario |
| `apiClient(path, opts)` | util | todos (vía hooks) | `fetch` al prefijo `/api/v1`, errores `ApiRequestError` |
| `labels.ts` | mapas enum → etiqueta/tono | exercises, routines, training, progress | Regiones, enfoques, sensaciones, equipo |
