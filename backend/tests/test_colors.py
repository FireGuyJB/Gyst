"""Tests for stored, changeable colors (feature 004)."""

from fastapi.testclient import TestClient

from app.palette import PALETTE, pick_color


def test_pick_color_avoids_taken_colors():
    taken = set(PALETTE[:-1])
    assert pick_color(taken) == PALETTE[-1]


def test_pick_color_falls_back_when_all_taken():
    assert pick_color(set(PALETTE)) in PALETTE


def test_new_goal_gets_a_palette_color(client: TestClient):
    goal = client.post("/goals", json={"title": "Run a marathon"}).json()
    assert goal["color"] in PALETTE


def test_change_goal_color(client: TestClient):
    goal_id = client.post("/goals", json={"title": "Run a marathon"}).json()["id"]

    response = client.patch(f"/goals/{goal_id}", json={"color": "lavender"})

    assert response.status_code == 200
    assert response.json()["color"] == "lavender"
    assert client.get(f"/goals/{goal_id}").json()["color"] == "lavender"


def test_unknown_color_is_rejected(client: TestClient):
    goal_id = client.post("/goals", json={"title": "Run a marathon"}).json()["id"]

    assert client.patch(f"/goals/{goal_id}", json={"color": "#ff0000"}).status_code == 422
    put = client.put(f"/goals/{goal_id}/supporting-goals/0", json={"title": "A", "color": "nope"})
    assert put.status_code == 422


def test_patch_unknown_goal_is_404(client: TestClient):
    assert client.patch("/goals/999", json={"color": "rose"}).status_code == 404


def test_supporting_goals_get_distinct_colors(client: TestClient):
    goal = client.post("/goals", json={"title": "Run a marathon"}).json()
    for position in range(8):
        client.put(
            f"/goals/{goal['id']}/supporting-goals/{position}", json={"title": f"SG {position}"}
        )

    colors = [s["color"] for s in client.get(f"/goals/{goal['id']}").json()["supporting_goals"]]
    assert len(set(colors + [goal["color"]])) == 9  # all different, primary included


def test_rename_keeps_color_and_color_can_change(client: TestClient):
    goal_id = client.post("/goals", json={"title": "Run a marathon"}).json()["id"]
    url = f"/goals/{goal_id}/supporting-goals/0"
    first = client.put(url, json={"title": "Diet"}).json()

    renamed = client.put(url, json={"title": "Nutrition"}).json()
    assert renamed["color"] == first["color"]

    recolored = client.put(url, json={"title": "Nutrition", "color": "fern"}).json()
    assert recolored["color"] == "fern"
    sg = client.get(f"/supporting-goals/{first['id']}").json()
    assert sg["color"] == "fern"
