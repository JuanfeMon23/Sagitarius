from decimal import Decimal

from app.modules.exercises.region_mapping import Region
from app.modules.progress.metrics import (
    compute_adherence,
    compute_volume,
    estimate_one_rep_max,
)


def test_epley_one_rep_max():
    assert estimate_one_rep_max(Decimal("100"), 10) == Decimal("133.33")
    assert estimate_one_rep_max(Decimal("80"), 1) == Decimal("82.67")


def test_volume_is_sum_of_reps_times_weight():
    assert compute_volume([(10, Decimal("50")), (5, Decimal("100"))]) == Decimal("1000")
    assert compute_volume([]) == Decimal("0")


def test_adherence_is_done_over_target():
    assert compute_adherence(sets_done=6, sets_target=9) == 0.6667
    assert compute_adherence(sets_done=3, sets_target=0) == 0.0


async def finish_session_with_sets(api, client, day_id: str, sets: list[tuple]) -> dict:
    session, session_exercise_id = await api.start_session_and_get_first_exercise(day_id)
    for reps, weight, feeling in sets:
        response = await api.log_set(
            session["id"], session_exercise_id, reps=reps, weight_kg=weight, feeling=feeling
        )
        assert response.status_code == 201, response.text
    await client.post(f"/api/v1/sessions/{session['id']}/finish")
    return session


async def test_exercise_progress_per_finished_session(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    await finish_session_with_sets(
        api,
        client,
        plan["day_id"],
        [(10, 60, "normal"), (8, 70, "pesado"), (6, 80, "pesado")],
    )

    response = await client.get(f"/api/v1/progress/exercises/{squat.id}")

    assert response.status_code == 200
    body = response.json()
    assert body["exercise"]["id"] == str(squat.id)
    assert len(body["sessions"]) == 1
    point = body["sessions"][0]
    assert point["max_weight_kg"] == 80
    assert point["volume_kg"] == 10 * 60 + 8 * 70 + 6 * 80
    # Epley per set: 80, 88.67, 96 -> the best one-rep max is the 6 x 80 set.
    assert point["estimated_one_rep_max_kg"] == 96
    assert point["sets_count"] == 3
    assert point["feelings"] == {
        "muy_debil": 0,
        "debil": 0,
        "normal": 1,
        "pesado": 2,
        "muy_pesado": 0,
    }


async def test_progress_ignores_the_session_in_progress(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])
    await api.log_set(session["id"], session_exercise_id)

    progress = await client.get(f"/api/v1/progress/exercises/{squat.id}")
    last = await client.get(f"/api/v1/progress/exercises/{squat.id}/last")

    assert progress.json()["sessions"] == []
    assert last.json()["session_id"] is None
    assert last.json()["sets"] == []


async def test_last_time_returns_sets_of_the_latest_finished_session(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    await finish_session_with_sets(api, client, plan["day_id"], [(10, 50, "debil")])
    latest = await finish_session_with_sets(
        api, client, plan["day_id"], [(8, 60, "normal"), (6, 65, "pesado")]
    )

    response = await client.get(f"/api/v1/progress/exercises/{squat.id}/last")

    body = response.json()
    assert body["session_id"] == latest["id"]
    assert [(item["set_number"], item["reps"], item["weight_kg"]) for item in body["sets"]] == [
        (1, 8, 60),
        (2, 6, 65),
    ]


async def test_progress_for_unknown_exercise_is_404(client):
    response = await client.get("/api/v1/progress/exercises/019e0000-0000-7000-8000-000000000000")

    assert response.status_code == 404


async def test_day_progress_has_volume_and_adherence(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")
    await api.add_exercise_to_day(routine["id"], day["id"], squat.id, target_sets=4)
    await finish_session_with_sets(
        api, client, day["id"], [(10, 50, "normal"), (10, 50, "normal"), (10, 50, "normal")]
    )

    response = await client.get(f"/api/v1/progress/days/{day['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["day_name"] == "Pierna"
    assert body["target_sets"] == 4
    assert len(body["sessions"]) == 1
    assert body["sessions"][0]["volume_kg"] == 1500
    assert body["sessions"][0]["sets_done"] == 3
    assert body["sessions"][0]["adherence"] == 0.75
