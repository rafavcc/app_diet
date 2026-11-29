import pytest

SOURCE, TARGET = "2026-11-01", "2026-11-02"


def day(client, date):
    return client.get("/entries", params={"date": date}).json()


def copy(client, **extra):
    body = {"source_date": SOURCE, "target_date": TARGET, **extra}
    return client.post("/entries/copy", json=body)


def test_daily_summary_scales_macros(client, log):
    log(f"{SOURCE}T12:00:00", grams=150)
    totals = client.get("/entries/daily-summary", params={"date": SOURCE}).json()["totals"]
    assert totals == {"carb_g": 42.0, "prot_g": 3.75, "fats_g": 0.3, "calories": 186.0}


def test_copy_without_replace_keeps_existing(client, log):
    log(f"{SOURCE}T12:00:00", grams=150)
    log(f"{TARGET}T12:00:00", grams=50)
    response = copy(client)
    assert response.status_code == 201
    assert (response.json()["copied"], response.json()["replaced"]) == (1, 0)
    assert sorted(e["grams"] for e in day(client, TARGET)) == [50, 150]
    assert len(day(client, SOURCE)) == 1


def test_copy_with_replace(client, log):
    log(f"{SOURCE}T12:00:00", grams=150)
    log(f"{TARGET}T12:00:00", grams=50)
    response = copy(client, replace=True)
    assert response.status_code == 201
    assert (response.json()["copied"], response.json()["replaced"]) == (1, 1)
    assert [e["grams"] for e in day(client, TARGET)] == [150]


def test_copy_replaces_only_selected_meals(client, log):
    log(f"{SOURCE}T12:00:00", "lunch", 150)
    log(f"{SOURCE}T20:00:00", "dinner", 160)
    log(f"{TARGET}T12:00:00", "lunch", 50)
    log(f"{TARGET}T20:00:00", "dinner", 60)
    assert copy(client, replace=True, meal_types=["lunch"]).status_code == 201
    result = {e["meal_type"]: e["grams"] for e in day(client, TARGET)}
    assert result == {"lunch": 150, "dinner": 60}


def test_copy_empty_day_is_404_and_deletes_nothing(client, log):
    log(f"{TARGET}T12:00:00")
    assert copy(client, replace=True).status_code == 404
    assert len(day(client, TARGET)) == 1


def test_update_entry_with_unknown_food_is_404(client, log):
    entry = log(f"{SOURCE}T12:00:00")
    assert client.put(f"/entries/{entry['id']}", json={"food_id": 999}).status_code == 404


def test_delete_entry(client, log):
    entry = log(f"{SOURCE}T12:00:00")
    assert client.delete(f"/entries/{entry['id']}").status_code == 204
    assert day(client, SOURCE) == []


def test_delete_entry_rejects_non_integer_id(client):
    assert client.delete("/entries/abc").status_code == 422


def test_foods_sorted_by_fats(client, food):
    client.post("/foods", json={"name": "Avocado", "fats_per_100g": 8.4})
    response = client.get("/foods", params={"sort": "fats"})
    assert response.status_code == 200
    assert [f["name"] for f in response.json()] == ["Avocado", "Rice"]


def test_zero_grams_is_rejected(client, food):
    assert client.post("/entries", json={"food_id": food["id"], "grams": 0}).status_code == 422


def test_entries_listed_in_chronological_order(client, log):
    log(f"{SOURCE}T20:00:00", "dinner")
    log(f"{SOURCE}T08:00:00", "breakfast")
    assert [e["meal_type"] for e in day(client, SOURCE)] == ["breakfast", "dinner"]


@pytest.mark.parametrize("field", ["grams", "food_id", "meal_type", "datetime"])
def test_update_entry_rejects_null(client, log, field):
    entry = log(f"{SOURCE}T12:00:00")
    assert client.put(f"/entries/{entry['id']}", json={field: None}).status_code == 422


@pytest.mark.parametrize("field", ["name", "carb_per_100g", "prot_per_100g", "fats_per_100g", "is_favourite"])
def test_update_food_rejects_null(client, food, field):
    assert client.put(f"/foods/{food['id']}", json={field: None}).status_code == 422


def test_partial_updates_still_work(client, food, log):
    entry = log(f"{SOURCE}T12:00:00")
    assert client.put(f"/entries/{entry['id']}", json={"grams": 200}).json()["grams"] == 200
    assert client.put(f"/foods/{food['id']}", json={"name": "Brown rice"}).json()["name"] == "Brown rice"


def test_food_in_use_needs_force_to_delete(client, food, log):
    log(f"{SOURCE}T12:00:00")
    assert client.delete(f"/foods/{food['id']}").status_code == 409
    assert client.delete(f"/foods/{food['id']}", params={"force": True}).status_code == 204
