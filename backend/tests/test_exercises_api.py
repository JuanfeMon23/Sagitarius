from app.modules.exercises.region_mapping import Region


async def names_of(client, **params) -> list[str]:
    response = await client.get("/api/v1/exercises", params=params)
    assert response.status_code == 200, response.text
    return [item["name_es"] for item in response.json()["items"]]


async def test_q_matches_spanish_or_english_name_case_insensitive(client, create_exercise):
    await create_exercise("Sentadilla", Region.LOWER, name_en="Squat")
    await create_exercise("Press de banca", Region.UPPER, name_en="Bench press")

    assert await names_of(client, q="SENTA") == ["Sentadilla"]
    assert await names_of(client, q="bench") == ["Press de banca"]


async def test_q_treats_like_wildcards_literally(client, create_exercise):
    await create_exercise("Sentadilla", Region.LOWER)

    assert await names_of(client, q="%") == []


async def test_region_and_equipment_filters(client, create_exercise):
    await create_exercise("Sentadilla", Region.LOWER, equipment="barbell")
    await create_exercise("Zancada", Region.LOWER, equipment="dumbbell")
    await create_exercise("Press", Region.UPPER, equipment="barbell")

    assert await names_of(client, region="lower", equipment="barbell") == ["Sentadilla"]


async def test_focus_returns_only_compatible_exercises(client, create_exercise):
    await create_exercise("Sentadilla", Region.LOWER)
    await create_exercise("Plancha", Region.CORE)
    await create_exercise("Burpee", Region.FULL_BODY)
    await create_exercise("Press", Region.UPPER)
    await create_exercise("Carrera", Region.CARDIO)

    assert await names_of(client, focus="lower") == ["Burpee", "Plancha", "Sentadilla"]
    assert len(await names_of(client, focus="full_body")) == 5


async def test_inactive_exercises_are_not_listed(client, create_exercise):
    await create_exercise("Visible", Region.LOWER)
    await create_exercise("Oculto", Region.LOWER, is_active=False)

    assert await names_of(client) == ["Visible"]


async def test_listing_is_paginated(client, create_exercise):
    for index in range(5):
        await create_exercise(f"Ejercicio {index}", Region.LOWER)

    response = await client.get("/api/v1/exercises", params={"page": 2, "page_size": 2})

    body = response.json()
    assert body["total"] == 5
    assert body["page"] == 2
    assert [item["name_es"] for item in body["items"]] == ["Ejercicio 2", "Ejercicio 3"]


async def test_get_exercise_detail_and_missing(client, create_exercise):
    squat = await create_exercise("Sentadilla", Region.LOWER)

    found = await client.get(f"/api/v1/exercises/{squat.id}")
    missing = await client.get("/api/v1/exercises/019e0000-0000-7000-8000-000000000000")

    assert found.status_code == 200
    assert found.json()["name_es"] == "Sentadilla"
    assert missing.status_code == 404
    assert missing.json()["message"] == "Ejercicio no encontrado"


async def test_create_custom_exercise_computes_region(client):
    response = await client.post(
        "/api/v1/exercises",
        json={"name_es": "Sentadilla búlgara", "primary_muscles": ["quadriceps", "glutes"]},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["region"] == "lower"
    assert body["source"] == "custom"
    assert body["is_active"] is True
    assert body["name_en"] == "Sentadilla búlgara"


async def test_create_custom_exercise_with_explicit_region_wins(client):
    response = await client.post(
        "/api/v1/exercises",
        json={"name_es": "Rodillas altas", "region": "cardio", "primary_muscles": ["quadriceps"]},
    )

    assert response.json()["region"] == "cardio"


async def test_create_custom_exercise_twice_gets_distinct_slugs(client):
    payload = {"name_es": "Mi ejercicio"}

    first = await client.post("/api/v1/exercises", json=payload)
    second = await client.post("/api/v1/exercises", json=payload)

    assert first.status_code == second.status_code == 201
    assert first.json()["slug"] != second.json()["slug"]


async def test_create_custom_exercise_rejects_blank_name(client):
    response = await client.post("/api/v1/exercises", json={"name_es": "   "})

    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"
