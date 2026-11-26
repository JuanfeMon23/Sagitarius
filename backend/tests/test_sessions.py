from app.modules.exercises.region_mapping import Region

SESSIONS = "/api/v1/sessions"


async def test_start_session_copies_plan_and_snapshots_day(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    lunge = await create_exercise("Zancada", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")
    await api.add_exercise_to_day(routine["id"], day["id"], squat.id, target_sets=4)
    await api.add_exercise_to_day(routine["id"], day["id"], lunge.id)

    response = await api.start_session(day["id"])

    assert response.status_code == 201
    body = response.json()
    assert body["day_name"] == "Pierna"
    assert body["day_focus"] == "lower"
    assert body["status"] == "in_progress"
    assert body["finished_at"] is None
    assert [item["exercise"]["name_es"] for item in body["exercises"]] == ["Sentadilla", "Zancada"]
    assert body["exercises"][0]["target"]["target_sets"] == 4
    assert body["exercises"][0]["sets"] == []


async def test_second_active_session_is_rejected_with_409(api, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    await api.start_session(plan["day_id"])

    response = await api.start_session(plan["day_id"])

    assert response.status_code == 409
    assert response.json()["code"] == "active_session_exists"
    assert "sesión activa" in response.json()["message"]


async def test_start_session_for_missing_day_is_404(api):
    response = await api.start_session("019e0000-0000-7000-8000-000000000000")

    assert response.status_code == 404


async def test_active_session_endpoint(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)

    before = await client.get(f"{SESSIONS}/active")
    started = (await api.start_session(plan["day_id"])).json()
    after = await client.get(f"{SESSIONS}/active")

    assert before.status_code == 404
    assert after.json()["id"] == started["id"]


async def test_log_three_sets_numbers_them_and_keeps_feeling_and_comment(
    api, client, create_exercise
):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])

    for weight, feeling in [(60, "normal"), (60, "pesado"), (62.5, "muy_pesado")]:
        response = await api.log_set(
            session["id"],
            session_exercise_id,
            weight_kg=weight,
            feeling=feeling,
            comment="se sintió bien",
        )
        assert response.status_code == 201, response.text

    detail = (await client.get(f"{SESSIONS}/{session['id']}")).json()
    sets = detail["exercises"][0]["sets"]
    assert [item["set_number"] for item in sets] == [1, 2, 3]
    assert sets[2]["weight_kg"] == 62.5
    assert sets[2]["feeling"] == "muy_pesado"
    assert sets[0]["comment"] == "se sintió bien"


async def test_set_validations(api, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])

    zero_reps = await api.log_set(session["id"], session_exercise_id, reps=0)
    negative_weight = await api.log_set(session["id"], session_exercise_id, weight_kg=-1)
    bad_feeling = await api.log_set(session["id"], session_exercise_id, feeling="genial")
    foreign_exercise = await api.log_set(session["id"], "019e0000-0000-7000-8000-000000000000")

    assert zero_reps.status_code == 422
    assert negative_weight.status_code == 422
    assert bad_feeling.status_code == 422
    assert foreign_exercise.status_code == 404


async def test_update_and_delete_set_renumbers_the_rest(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])
    created = [
        (await api.log_set(session["id"], session_exercise_id, reps=reps)).json()
        for reps in (10, 8, 6)
    ]

    patched = await client.patch(
        "/api/v1/sets/" + created[0]["id"], json={"reps": 12, "comment": "ok"}
    )
    invalid = await client.patch("/api/v1/sets/" + created[0]["id"], json={"reps": 0})
    deleted = await client.delete("/api/v1/sets/" + created[0]["id"])
    detail = (await client.get(f"{SESSIONS}/{session['id']}")).json()

    assert patched.json()["reps"] == 12
    assert invalid.status_code == 422
    assert deleted.status_code == 204
    assert [(item["set_number"], item["reps"]) for item in detail["exercises"][0]["sets"]] == [
        (1, 8),
        (2, 6),
    ]


async def test_finish_session_and_block_further_changes(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])

    finished = await client.post(f"{SESSIONS}/{session['id']}/finish")
    again = await client.post(f"{SESSIONS}/{session['id']}/finish")
    late_set = await api.log_set(session["id"], session_exercise_id)
    new_session = await api.start_session(plan["day_id"])

    assert finished.status_code == 200
    assert finished.json()["status"] == "finished"
    assert finished.json()["finished_at"] is not None
    assert again.status_code == 409
    assert late_set.status_code == 409
    assert new_session.status_code == 201


async def test_add_compatible_exercise_to_session_and_reject_incompatible(
    api, client, create_exercise
):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plank = await create_exercise("Plancha", Region.CORE)
    bench_press = await create_exercise("Press de banca", Region.UPPER)
    plan = await api.build_leg_day(squat)
    session, _ = await api.start_session_and_get_first_exercise(plan["day_id"])

    added = await client.post(
        f"{SESSIONS}/{session['id']}/exercises", json={"exercise_id": str(plank.id)}
    )
    duplicated = await client.post(
        f"{SESSIONS}/{session['id']}/exercises", json={"exercise_id": str(plank.id)}
    )
    rejected = await client.post(
        f"{SESSIONS}/{session['id']}/exercises", json={"exercise_id": str(bench_press.id)}
    )

    assert added.status_code == 201
    assert added.json()["position"] == 2
    assert added.json()["target"] is None
    assert duplicated.status_code == 409
    assert rejected.status_code == 422
    assert rejected.json()["message"] == "Este ejercicio no corresponde al enfoque del día"


async def test_skip_exercise_removes_it_unless_it_has_sets(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    lunge = await create_exercise("Zancada", Region.LOWER)
    routine = await api.create_routine()
    day = await api.create_day(routine["id"], "Pierna", "lower")
    await api.add_exercise_to_day(routine["id"], day["id"], squat.id)
    await api.add_exercise_to_day(routine["id"], day["id"], lunge.id)
    session = (await api.start_session(day["id"])).json()
    squat_item, lunge_item = session["exercises"]
    await api.log_set(session["id"], squat_item["id"])

    skipped = await client.delete(f"{SESSIONS}/{session['id']}/exercises/{lunge_item['id']}")
    blocked = await client.delete(f"{SESSIONS}/{session['id']}/exercises/{squat_item['id']}")
    detail = (await client.get(f"{SESSIONS}/{session['id']}")).json()

    assert skipped.status_code == 204
    assert blocked.status_code == 409
    assert [item["id"] for item in detail["exercises"]] == [squat_item["id"]]


async def test_history_lists_sessions_newest_first_with_totals(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    first, first_item = await api.start_session_and_get_first_exercise(plan["day_id"])
    await api.log_set(first["id"], first_item, reps=10, weight_kg=50)
    await api.log_set(first["id"], first_item, reps=5, weight_kg=100)
    await client.post(f"{SESSIONS}/{first['id']}/finish")
    second = (await api.start_session(plan["day_id"])).json()

    response = await client.get(SESSIONS, params={"page": 1})

    body = response.json()
    assert body["total"] == 2
    assert [item["id"] for item in body["items"]] == [second["id"], first["id"]]
    assert body["items"][1]["set_count"] == 2
    assert body["items"][1]["total_volume_kg"] == 1000
    assert body["items"][1]["exercise_count"] == 1


async def test_session_targets_are_a_copy_that_can_be_edited_without_touching_the_routine(
    api, client, create_exercise
):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, session_exercise_id = await api.start_session_and_get_first_exercise(plan["day_id"])

    patched = await client.patch(
        f"{SESSIONS}/{session['id']}/exercises/{session_exercise_id}",
        json={"target_sets": 5, "target_weight_kg": 100, "notes": "subir"},
    )
    invalid = await client.patch(
        f"{SESSIONS}/{session['id']}/exercises/{session_exercise_id}",
        json={"target_reps_min": 20},
    )
    routine = (await client.get(f"/api/v1/routines/{plan['routine_id']}")).json()
    detail = (await client.get(f"{SESSIONS}/{session['id']}")).json()

    assert patched.status_code == 200
    assert patched.json()["target"]["target_sets"] == 5
    assert patched.json()["target"]["target_reps_min"] == 8
    assert invalid.status_code == 422
    assert detail["exercises"][0]["target"]["target_weight_kg"] == 100
    assert routine["days"][0]["exercises"][0]["target_sets"] == 3
    assert routine["days"][0]["exercises"][0]["target_weight_kg"] is None


async def test_session_target_does_not_follow_later_plan_edits(api, client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)
    plan = await api.build_leg_day(squat)
    session, _ = await api.start_session_and_get_first_exercise(plan["day_id"])
    routine = (await client.get(f"/api/v1/routines/{plan['routine_id']}")).json()
    day_exercise_id = routine["days"][0]["exercises"][0]["id"]

    await client.patch(
        f"/api/v1/routines/{plan['routine_id']}/days/{plan['day_id']}/exercises/{day_exercise_id}",
        json={"target_sets": 9},
    )
    detail = (await client.get(f"{SESSIONS}/{session['id']}")).json()

    assert detail["exercises"][0]["target"]["target_sets"] == 3
