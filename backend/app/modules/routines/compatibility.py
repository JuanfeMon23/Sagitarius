"""Pure compatibility rule between a day focus and an exercise region (no I/O)."""

from app.modules.exercises.region_mapping import Region
from app.modules.routines.models import DayFocus

_REGIONS_BY_FOCUS: dict[DayFocus, frozenset[Region]] = {
    DayFocus.UPPER: frozenset({Region.UPPER, Region.CORE}),
    DayFocus.LOWER: frozenset({Region.LOWER, Region.CORE}),
    DayFocus.CORE: frozenset({Region.CORE}),
    DayFocus.CARDIO: frozenset({Region.CARDIO}),
    DayFocus.FULL_BODY: frozenset(Region),
}


def compatible_regions(focus: DayFocus) -> frozenset[Region]:
    """Regions an exercise may have to be used on a day with this focus.

    A full_body exercise is compatible with every focus.
    """
    return _REGIONS_BY_FOCUS[focus] | {Region.FULL_BODY}


def is_exercise_compatible(focus: DayFocus, region: Region) -> bool:
    return region in compatible_regions(focus)
