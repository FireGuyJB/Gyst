"""Tests for ready-made charts and the task library (feature 006)."""

from fastapi.testclient import TestClient

from app.palette import PALETTE
from app.presets import CHARTS, TASK_LIBRARY
from app.schemas import TaskSet

# --- The content itself ---------------------------------------------------------
# Every preset task is built with TaskSet(...), so a task with bad fields (say,
# "days" with no weekdays) fails when app/presets.py is imported. These tests
# check the rules TaskSet can't: the shape of each chart.


def test_every_chart_has_8_supporting_goals_of_8_tasks():
    assert len(CHARTS) >= 5
    for chart in CHARTS:
        assert len(chart.supporting_goals) == 8, chart.slug
        for sg in chart.supporting_goals:
            assert len(sg.tasks) == 8, (chart.slug, sg.title)
            assert all(isinstance(t, TaskSet) for t in sg.tasks)


def test_chart_slugs_are_unique():
    slugs = [chart.slug for chart in CHARTS]
    assert len(set(slugs)) == len(slugs)


def test_no_preset_uses_once():
    chart_tasks = [t for c in CHARTS for sg in c.supporting_goals for t in sg.tasks]
    library_tasks = [entry.task for entry in TASK_LIBRARY]
    assert all(t.frequency != "once" for t in chart_tasks + library_tasks)


def test_library_has_30_to_50_tasks_in_categories():
    assert 30 <= len(TASK_LIBRARY) <= 50
    categories = {entry.category for entry in TASK_LIBRARY}
    assert len(categories) >= 4
    titles = [entry.task.title for entry in TASK_LIBRARY]
    assert len(set(titles)) == len(titles)  # no duplicates


# --- The API --------------------------------------------------------------------


def test_list_presets(client: TestClient):
    response = client.get("/presets")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == len(CHARTS)
    # Just the summary: the 64 tasks only matter once you pick a chart.
    assert all(set(preset) == {"slug", "title", "description"} for preset in body)
    assert body[0] == {
        "slug": CHARTS[0].slug,
        "title": CHARTS[0].title,
        "description": CHARTS[0].description,
    }


def test_create_goal_from_preset(client: TestClient):
    chart = CHARTS[0]

    response = client.post(f"/presets/{chart.slug}/goals")

    assert response.status_code == 201
    goal = response.json()
    assert goal["title"] == chart.title
    detail = client.get(f"/goals/{goal['id']}").json()
    assert [sg["position"] for sg in detail["supporting_goals"]] == list(range(8))
    assert [sg["title"] for sg in detail["supporting_goals"]] == [
        sg.title for sg in chart.supporting_goals
    ]
    for sg, preset_sg in zip(detail["supporting_goals"], chart.supporting_goals, strict=True):
        tasks = client.get(f"/supporting-goals/{sg['id']}").json()["tasks"]
        assert [t["position"] for t in tasks] == list(range(8))
        assert [t["title"] for t in tasks] == [t.title for t in preset_sg.tasks]
        assert [t["frequency"] for t in tasks] == [t.frequency for t in preset_sg.tasks]
    # It's a normal goal: it shows up in the list like any other.
    assert [g["id"] for g in client.get("/goals").json()] == [goal["id"]]


def test_preset_colors_distinct(client: TestClient):
    goal = client.post(f"/presets/{CHARTS[1].slug}/goals").json()

    detail = client.get(f"/goals/{goal['id']}").json()
    colors = [goal["color"]] + [sg["color"] for sg in detail["supporting_goals"]]
    assert len(set(colors)) == 9
    assert all(color in PALETTE for color in colors)


def test_unknown_preset_is_404(client: TestClient):
    response = client.post("/presets/no-such-chart/goals")

    assert (response.status_code, response.json()) == (404, {"detail": "Preset not found"})
    assert client.get("/goals").json() == []


def test_task_library(client: TestClient):
    response = client.get("/task-library")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == len(TASK_LIBRARY)
    first = TASK_LIBRARY[0]
    assert body[0] == {"category": first.category} | first.task.model_dump()
    assert set(body[0]) == {
        "category",
        "title",
        "description",
        "duration_minutes",
        "frequency",
        "weekdays",
        "times_per_week",
        "times_per_day",
    }
