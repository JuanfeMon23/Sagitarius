import pytest

from app.modules.exercises.region_mapping import Region
from app.modules.routines import DayFocus, compatible_regions, is_exercise_compatible

COMPATIBILITY_MESSAGE = "Este ejercicio no corresponde al enfoque del día"


@pytest.mark.parametrize(
    ("focus", "region", "expected"),
    [
        (DayFocus.UPPER, Region.UPPER, True),
        (DayFocus.UPPER, Region.CORE, True),
        (DayFocus.UPPER, Region.LOWER, False),
        (DayFocus.UPPER, Region.CARDIO, False),
        (DayFocus.LOWER, Region.LOWER, True),
        (DayFocus.LOWER, Region.CORE, True),
        (DayFocus.LOWER, Region.UPPER, False),
        (DayFocus.CORE, Region.CORE, True),
        (DayFocus.CORE, Region.UPPER, False),
        (DayFocus.CORE, Region.LOWER, False),
        (DayFocus.CARDIO, Region.CARDIO, True),
        (DayFocus.CARDIO, Region.CORE, False),
    ],
)
def test_focus_accepts_only_its_regions(focus, region, expected):
    assert is_exercise_compatible(focus, region) is expected


@pytest.mark.parametrize("focus", list(DayFocus))
def test_full_body_region_is_compatible_with_every_focus(focus):
    assert is_exercise_compatible(focus, Region.FULL_BODY)


@pytest.mark.parametrize("region", list(Region))
def test_full_body_focus_accepts_every_region(region):
    assert is_exercise_compatible(DayFocus.FULL_BODY, region)


def test_compatible_regions_of_lower_focus():
    assert compatible_regions(DayFocus.LOWER) == {Region.LOWER, Region.CORE, Region.FULL_BODY}


async def test_bench_press_on_leg_day_is_rejected_with_422(api, create_exercise):
    bench_press = await create_exercise("Press de banca", Region.UPPER)
    routine = await api.create_routine()
    leg_day = await api.create_day(routine["id"], "Pierna", "lower")

    response = await api.add_exercise_to_day(routine["id"], leg_day["id"], bench_press.id)

    assert response.status_code == 422
    body = response.json()
    assert body["message"] == COMPATIBILITY_MESSAGE
    assert body["code"] == "exercise_not_compatible"


async def test_squat_on_leg_day_is_accepted_with_targets(api, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    routine = await api.create_routine()
    leg_day = await api.create_day(routine["id"], "Pierna", "lower")

    response = await api.add_exercise_to_day(
        routine["id"], leg_day["id"], squat.id, target_weight_kg=80, rest_seconds=120
    )

    assert response.status_code == 201
    body = response.json()
    assert body["exercise"]["name_es"] == "Sentadilla"
    assert body["position"] == 1
    assert body["target_sets"] == 3
    assert body["target_weight_kg"] == 80
    assert body["rest_seconds"] == 120


async def test_full_body_day_accepts_any_region(api, create_exercise):
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Completo", "full_body")
    for index, region in enumerate(Region):
        exercise = await create_exercise(f"Ejercicio {index}", region)
        response = await api.add_exercise_to_day(routine["id"], day["id"], exercise.id)
        assert response.status_code == 201, region


async def test_full_body_exercise_is_accepted_on_a_cardio_day(api, create_exercise):
    burpee = await create_exercise("Burpee", Region.FULL_BODY)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Cardio", "cardio")

    response = await api.add_exercise_to_day(routine["id"], day["id"], burpee.id)

    assert response.status_code == 201


async def test_inactive_exercise_cannot_be_added(api, create_exercise):
    retired = await create_exercise("Retirado", Region.LOWER, is_active=False)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")

    response = await api.add_exercise_to_day(routine["id"], day["id"], retired.id)

    assert response.status_code == 422


async def test_invalid_rep_range_is_rejected(api, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")

    response = await api.add_exercise_to_day(
        routine["id"], day["id"], squat.id, target_reps_min=12, target_reps_max=8
    )

    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"


async def test_changing_day_focus_rejects_incompatible_existing_exercises(
    api, client, create_exercise
):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)

    response = await client.patch(
        f"/api/v1/routines/{plan['routine_id']}/days/{plan['day_id']}", json={"focus": "upper"}
    )

    assert response.status_code == 422
    assert response.json()["code"] == "exercise_not_compatible"


async def test_routine_detail_nests_days_and_exercises(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)

    response = await client.get(f"/api/v1/routines/{plan['routine_id']}")

    assert response.status_code == 200
    body = response.json()
    assert [day["name"] for day in body["days"]] == ["Pierna"]
    assert body["days"][0]["exercises"][0]["exercise"]["id"] == str(squat.id)


async def test_routine_crud_and_archive_filter(api, client):
    routine = await api.create_routine("Fuerza")

    patched = await client.patch(
        f"/api/v1/routines/{routine['id']}", json={"description": "5x5", "is_archived": True}
    )
    visible = await client.get("/api/v1/routines")
    with_archived = await client.get("/api/v1/routines", params={"include_archived": True})
    deleted = await client.delete(f"/api/v1/routines/{routine['id']}")
    missing = await client.get(f"/api/v1/routines/{routine['id']}")

    assert patched.json()["description"] == "5x5"
    assert visible.json() == []
    assert [item["id"] for item in with_archived.json()] == [routine["id"]]
    assert deleted.status_code == 204
    assert missing.status_code == 404
    assert missing.json()["code"] == "not_found"


async def test_reorder_days_swaps_positions_in_one_transaction(api, client):
    routine = await api.create_routine()
    first_day = await api.create_day(routine["id"], "Lunes", "upper")
    second_day = await api.create_day(routine["id"], "Martes", "lower")

    response = await client.put(
        f"/api/v1/routines/{routine['id']}/days/order",
        json={"ids": [second_day["id"], first_day["id"]]},
    )

    assert response.status_code == 200
    assert [day["name"] for day in response.json()] == ["Martes", "Lunes"]
    assert [day["position"] for day in response.json()] == [1, 2]


async def test_reorder_exercises_swaps_positions(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    lunge = await create_exercise("Zancada", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")
    first = (await api.add_exercise_to_day(routine["id"], day["id"], squat.id)).json()
    second = (await api.add_exercise_to_day(routine["id"], day["id"], lunge.id)).json()

    response = await client.put(
        f"/api/v1/routines/{routine['id']}/days/{day['id']}/exercises/order",
        json={"ids": [second["id"], first["id"]]},
    )

    assert response.status_code == 200
    assert [item["exercise"]["name_es"] for item in response.json()] == ["Zancada", "Sentadilla"]


async def test_reorder_with_unknown_ids_is_rejected(api, client):
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Lunes", "upper")

    response = await client.put(
        f"/api/v1/routines/{routine['id']}/days/order",
        json={"ids": [day["id"], "019e0000-0000-7000-8000-000000000000"]},
    )

    assert response.status_code == 422


async def test_remove_day_exercise_and_update_targets(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    base = f"/api/v1/routines/{plan['routine_id']}/days/{plan['day_id']}/exercises"
    day_exercise_id = (await client.get(f"/api/v1/routines/{plan['routine_id']}")).json()["days"][
        0
    ]["exercises"][0]["id"]

    updated = await client.patch(f"{base}/{day_exercise_id}", json={"target_sets": 5})
    removed = await client.delete(f"{base}/{day_exercise_id}")

    assert updated.json()["target_sets"] == 5
    assert removed.status_code == 204
