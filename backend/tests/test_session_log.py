from datetime import UTC, datetime, timedelta

from app.modules.exercises.region_mapping import Region

COMPATIBILITY_MESSAGE = "Este ejercicio no corresponde al enfoque del día"


def days_ago(days: int) -> str:
    return (datetime.now(UTC) - timedelta(days=days)).isoformat()


def logged_exercise(exercise_id, position: int = 1, sets: int = 3, **fields) -> dict:
    return {
        "exercise_id": str(exercise_id),
        "position": position,
        "sets": [
            {"reps": 10 - index, "weight_kg": 60 + index * 5, "feeling": "normal"}
            for index in range(sets)
        ],
        **fields,
    }


async def build_two_exercise_leg_day(api, create_exercise) -> dict:
    squat = await create_exercise("Sentadilla", Region.LOWER)
    lunge = await create_exercise("Zancada", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")
    await api.add_exercise_to_day(
        routine["id"], day["id"], squat.id, target_sets=4, target_weight_kg=80
    )
    await api.add_exercise_to_day(routine["id"], day["id"], lunge.id, target_sets=3)
    return {"routine_id": routine["id"], "day_id": day["id"], "squat": squat, "lunge": lunge}


async def post_log(client, day_id: str, exercises: list[dict], **fields):
    body = {"routine_day_id": day_id, "started_at": days_ago(2), "exercises": exercises, **fields}
    return await client.post("/api/v1/sessions/log", json=body)


async def test_template_preloads_plan_targets_without_last_time(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)

    response = await client.get(
        f"/api/v1/routines/{plan['routine_id']}/days/{plan['day_id']}/template"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["routine_day_id"] == plan["day_id"]
    assert body["day_name"] == "Pierna"
    assert body["day_focus"] == "lower"
    first, second = body["exercises"]
    assert first["exercise"]["name_es"] == "Sentadilla"
    assert first["position"] == 1
    assert first["target_sets"] == 4
    assert first["target_weight_kg"] == 80
    assert first["last"] is None
    assert second["position"] == 2


async def test_template_includes_last_time_sets(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    await post_log(client, plan["day_id"], [logged_exercise(plan["squat"].id)])

    response = await client.get(
        f"/api/v1/routines/{plan['routine_id']}/days/{plan['day_id']}/template"
    )

    last = response.json()["exercises"][0]["last"]
    assert [item["set_number"] for item in last["sets"]] == [1, 2, 3]
    assert last["sets"][0]["reps"] == 10
    assert last["sets"][0]["weight_kg"] == 60
    assert response.json()["exercises"][1]["last"] is None


async def test_template_for_day_of_another_routine_is_404(api, client):
    first_routine = await api.create_routine("A")
    second_routine = await api.create_routine("B")
    day = await api.create_day(first_routine["id"], "Lunes", "upper")

    response = await client.get(
        f"/api/v1/routines/{second_routine['id']}/days/{day['id']}/template"
    )

    assert response.status_code == 404


async def test_log_creates_finished_past_session_with_edited_targets_and_keeps_routine(
    api, client, create_exercise
):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    started_at = days_ago(2)

    response = await post_log(
        client,
        plan["day_id"],
        [
            logged_exercise(
                plan["squat"].id, 1, target_sets=5, target_weight_kg=90, notes="pesado"
            ),
            logged_exercise(plan["lunge"].id, 2),
        ],
        started_at=started_at,
        notes="Buen día",
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "finished"
    assert body["day_name"] == "Pierna"
    assert body["day_focus"] == "lower"
    assert body["notes"] == "Buen día"
    assert datetime.fromisoformat(body["started_at"]) == datetime.fromisoformat(started_at)
    assert body["finished_at"] == body["started_at"]
    squat_item, lunge_item = body["exercises"]
    assert squat_item["target"]["target_sets"] == 5
    assert squat_item["target"]["target_weight_kg"] == 90
    assert squat_item["target"]["notes"] == "pesado"
    assert lunge_item["target"] is None
    assert [item["set_number"] for item in squat_item["sets"]] == [1, 2, 3]
    assert [item["reps"] for item in squat_item["sets"]] == [10, 9, 8]
    routine = (await client.get(f"/api/v1/routines/{plan['routine_id']}")).json()
    plan_exercise = routine["days"][0]["exercises"][0]
    assert plan_exercise["target_sets"] == 4
    assert plan_exercise["target_weight_kg"] == 80


async def test_log_uses_finished_at_when_given(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    started_at = datetime.now(UTC) - timedelta(days=1)
    finished_at = started_at + timedelta(hours=1)

    response = await post_log(
        client,
        plan["day_id"],
        [logged_exercise(plan["squat"].id)],
        started_at=started_at.isoformat(),
        finished_at=finished_at.isoformat(),
    )

    assert datetime.fromisoformat(response.json()["finished_at"]) == finished_at


async def test_log_rejects_future_start_finish_before_start_and_naive_dates(
    api, client, create_exercise
):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    exercises = [logged_exercise(plan["squat"].id)]

    future = await post_log(client, plan["day_id"], exercises, started_at=days_ago(-1))
    reversed_dates = await post_log(
        client, plan["day_id"], exercises, started_at=days_ago(1), finished_at=days_ago(2)
    )
    naive = await post_log(client, plan["day_id"], exercises, started_at="2026-01-01T10:00:00")

    for response in (future, reversed_dates, naive):
        assert response.status_code == 422
        assert response.json()["code"] == "validation_error"


async def test_log_rejects_bench_press_on_leg_day(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    bench_press = await create_exercise("Press de banca", Region.UPPER)

    response = await post_log(
        client,
        plan["day_id"],
        [logged_exercise(plan["squat"].id), logged_exercise(bench_press.id, 2)],
    )

    assert response.status_code == 422
    assert response.json()["code"] == "exercise_not_compatible"
    assert response.json()["message"] == COMPATIBILITY_MESSAGE
    history = (await client.get("/api/v1/sessions")).json()
    assert history["total"] == 0


async def test_log_rejects_inactive_duplicate_and_repeated_position(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    retired = await create_exercise("Retirado", Region.LOWER, is_active=False)
    squat_id = plan["squat"].id

    inactive = await post_log(client, plan["day_id"], [logged_exercise(retired.id)])
    duplicated = await post_log(
        client, plan["day_id"], [logged_exercise(squat_id, 1), logged_exercise(squat_id, 2)]
    )
    repeated_position = await post_log(
        client,
        plan["day_id"],
        [logged_exercise(squat_id, 1), logged_exercise(plan["lunge"].id, 1)],
    )

    assert inactive.status_code == 422
    assert inactive.json()["code"] == "exercise_inactive"
    assert duplicated.status_code == 422
    assert duplicated.json()["code"] == "duplicate_exercise"
    assert repeated_position.status_code == 422


async def test_log_validates_targets_and_sets_before_the_database(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    squat_id = plan["squat"].id
    invalid_exercises = [
        logged_exercise(squat_id, target_sets=0),
        logged_exercise(squat_id, target_reps_min=12, target_reps_max=8),
        logged_exercise(squat_id, target_weight_kg=-1),
        logged_exercise(squat_id, rest_seconds=-5),
        {**logged_exercise(squat_id), "sets": [{"reps": 0, "weight_kg": 50, "feeling": "normal"}]},
        {**logged_exercise(squat_id), "sets": [{"reps": 5, "weight_kg": -1, "feeling": "normal"}]},
        {**logged_exercise(squat_id), "sets": [{"reps": 5, "weight_kg": 50, "feeling": "genial"}]},
    ]

    for invalid in invalid_exercises:
        response = await post_log(client, plan["day_id"], [invalid])
        assert response.status_code == 422, invalid
        assert response.json()["code"] == "validation_error", invalid


async def test_log_for_missing_day_is_404(client):
    response = await post_log(client, "019e0000-0000-7000-8000-000000000000", [])

    assert response.status_code == 404


async def test_log_does_not_conflict_with_active_session(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    await api.start_session(plan["day_id"])

    response = await post_log(client, plan["day_id"], [logged_exercise(plan["squat"].id)])

    assert response.status_code == 201
    active = await client.get("/api/v1/sessions/active")
    assert active.status_code == 200
    assert active.json()["status"] == "in_progress"


async def test_put_log_replaces_date_notes_exercises_targets_and_sets(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    created = (
        await post_log(
            client,
            plan["day_id"],
            [logged_exercise(plan["squat"].id, 1), logged_exercise(plan["lunge"].id, 2)],
        )
    ).json()
    new_started_at = days_ago(3)

    response = await client.put(
        f"/api/v1/sessions/{created['id']}/log",
        json={
            "started_at": new_started_at,
            "notes": "Corregido",
            "exercises": [
                {
                    "exercise_id": str(plan["lunge"].id),
                    "position": 1,
                    "target_sets": 2,
                    "sets": [{"reps": 12, "weight_kg": 30, "feeling": "debil", "comment": "ok"}],
                }
            ],
        },
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["id"] == created["id"]
    assert body["status"] == "finished"
    assert body["notes"] == "Corregido"
    assert datetime.fromisoformat(body["started_at"]) == datetime.fromisoformat(new_started_at)
    assert body["finished_at"] == body["started_at"]
    assert len(body["exercises"]) == 1
    assert body["exercises"][0]["exercise"]["name_es"] == "Zancada"
    assert body["exercises"][0]["target"]["target_sets"] == 2
    assert [(item["reps"], item["comment"]) for item in body["exercises"][0]["sets"]] == [
        (12, "ok")
    ]


async def test_put_log_corrects_a_single_set_and_progress_follows(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    created = (await post_log(client, plan["day_id"], [logged_exercise(plan["squat"].id)])).json()
    corrected = logged_exercise(plan["squat"].id)
    corrected["sets"][2] = {"reps": 6, "weight_kg": 100, "feeling": "muy_pesado"}

    await client.put(
        f"/api/v1/sessions/{created['id']}/log",
        json={"started_at": created["started_at"], "exercises": [corrected]},
    )
    progress = (await client.get(f"/api/v1/progress/exercises/{plan['squat'].id}")).json()

    point = progress["sessions"][0]
    assert point["max_weight_kg"] == 100
    assert point["feelings"]["muy_pesado"] == 1


async def test_put_log_rejects_unknown_session_and_in_progress_session(
    api, client, create_exercise
):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    live = (await api.start_session(plan["day_id"])).json()
    body = {"started_at": days_ago(1), "exercises": []}

    missing = await client.put(
        "/api/v1/sessions/019e0000-0000-7000-8000-000000000000/log", json=body
    )
    in_progress = await client.put(f"/api/v1/sessions/{live['id']}/log", json=body)

    assert missing.status_code == 404
    assert in_progress.status_code == 409


async def test_put_log_validates_compatibility(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    bench_press = await create_exercise("Press de banca", Region.UPPER)
    created = (await post_log(client, plan["day_id"], [logged_exercise(plan["squat"].id)])).json()

    response = await client.put(
        f"/api/v1/sessions/{created['id']}/log",
        json={"started_at": created["started_at"], "exercises": [logged_exercise(bench_press.id)]},
    )

    assert response.status_code == 422
    assert response.json()["code"] == "exercise_not_compatible"
    unchanged = (await client.get(f"/api/v1/sessions/{created['id']}")).json()
    assert len(unchanged["exercises"][0]["sets"]) == 3


async def test_progress_orders_by_training_date_not_by_creation(api, client, create_exercise):
    plan = await build_two_exercise_leg_day(api, create_exercise)
    squat_id = plan["squat"].id
    newer = datetime.now(UTC) - timedelta(days=1)
    older = datetime.now(UTC) - timedelta(days=10)
    await post_log(
        client, plan["day_id"], [logged_exercise(squat_id, sets=1)], started_at=newer.isoformat()
    )
    await post_log(
        client, plan["day_id"], [logged_exercise(squat_id, sets=2)], started_at=older.isoformat()
    )

    progress = (await client.get(f"/api/v1/progress/exercises/{squat_id}")).json()
    last = (await client.get(f"/api/v1/progress/exercises/{squat_id}/last")).json()

    assert [point["sets_count"] for point in progress["sessions"]] == [2, 1]
    assert datetime.fromisoformat(progress["sessions"][0]["started_at"]) == older
    assert datetime.fromisoformat(last["started_at"]) == newer
    assert len(last["sets"]) == 1
