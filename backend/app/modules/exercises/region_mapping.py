"""Pure mapping from free-exercise-db muscles/category to a body region."""

from collections.abc import Iterable
from enum import StrEnum


class Region(StrEnum):
    UPPER = "upper"
    LOWER = "lower"
    CORE = "core"
    FULL_BODY = "full_body"
    CARDIO = "cardio"


CARDIO_CATEGORY = "cardio"

UPPER_MUSCLES = frozenset(
    {
        "chest",
        "shoulders",
        "triceps",
        "biceps",
        "forearms",
        "lats",
        "middle back",
        "traps",
        "neck",
    }
)
LOWER_MUSCLES = frozenset(
    {"quadriceps", "hamstrings", "glutes", "calves", "adductors", "abductors"}
)
CORE_MUSCLES = frozenset({"abdominals", "lower back"})


def map_region(primary_muscles: Iterable[str], category: str | None) -> Region:
    """Return the region of an exercise; never None.

    Rules, in order:
    1. category "cardio" -> cardio (wins over any muscle).
    2. primaries from both upper and lower groups -> full_body.
    3. only upper (core allowed alongside) -> upper; only lower (core allowed) -> lower.
    4. only core -> core.
    5. no recognized primary muscle (empty or unknown) -> full_body, the region compatible
       with every day focus.
    """
    if category == CARDIO_CATEGORY:
        return Region.CARDIO

    muscles = set(primary_muscles)
    has_upper = bool(muscles & UPPER_MUSCLES)
    has_lower = bool(muscles & LOWER_MUSCLES)
    has_core = bool(muscles & CORE_MUSCLES)

    if has_upper and has_lower:
        return Region.FULL_BODY
    if has_upper:
        return Region.UPPER
    if has_lower:
        return Region.LOWER
    if has_core:
        return Region.CORE
    return Region.FULL_BODY
