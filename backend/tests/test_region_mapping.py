import pytest

from app.modules.exercises.region_mapping import Region, map_region

UPPER_MUSCLES = [
    "chest",
    "shoulders",
    "triceps",
    "biceps",
    "forearms",
    "lats",
    "middle back",
    "traps",
    "neck",
]
LOWER_MUSCLES = ["quadriceps", "hamstrings", "glutes", "calves", "adductors", "abductors"]
CORE_MUSCLES = ["abdominals", "lower back"]


@pytest.mark.parametrize("muscle", UPPER_MUSCLES)
def test_upper_muscle_maps_to_upper(muscle):
    assert map_region([muscle], "strength") == Region.UPPER


@pytest.mark.parametrize("muscle", LOWER_MUSCLES)
def test_lower_muscle_maps_to_lower(muscle):
    assert map_region([muscle], "strength") == Region.LOWER


@pytest.mark.parametrize("muscle", CORE_MUSCLES)
def test_core_muscle_maps_to_core(muscle):
    assert map_region([muscle], "strength") == Region.CORE


def test_upper_and_lower_primaries_map_to_full_body():
    assert map_region(["chest", "quadriceps"], "strength") == Region.FULL_BODY


def test_upper_and_lower_primaries_with_core_still_full_body():
    assert map_region(["shoulders", "glutes", "abdominals"], "olympic weightlifting") == (
        Region.FULL_BODY
    )


def test_upper_with_core_primaries_stays_upper():
    assert map_region(["chest", "abdominals"], "strength") == Region.UPPER


def test_lower_with_core_primaries_stays_lower():
    assert map_region(["hamstrings", "lower back"], "strength") == Region.LOWER


def test_cardio_category_wins_over_muscles():
    assert map_region(["quadriceps"], "cardio") == Region.CARDIO


def test_cardio_category_without_muscles_is_cardio():
    assert map_region([], "cardio") == Region.CARDIO


def test_unrecognized_muscle_falls_back_to_full_body():
    assert map_region(["tentacles"], "strength") == Region.FULL_BODY


def test_no_muscles_and_not_cardio_falls_back_to_full_body():
    assert map_region([], "stretching") == Region.FULL_BODY


def test_unrecognized_muscle_is_ignored_when_a_recognized_one_exists():
    assert map_region(["tentacles", "chest"], "strength") == Region.UPPER


def test_bench_press_is_upper():
    assert map_region(["chest"], "powerlifting") == Region.UPPER


def test_squat_is_lower():
    assert map_region(["quadriceps"], "powerlifting") == Region.LOWER
