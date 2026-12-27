"""Tests for the daily checklist: today's tasks, ticks and weekly progress (feature 005).

Dates used: 2026-12-27 is a Sunday, so 2026-12-28 starts a new week (Monday).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.models import TaskCompletion

SUN_BEFORE = "2026-12-27"  # the Sunday of the week before
MON, TUE, WED = "2026-12-28", "2026-12-29", "2026-12-30"


@pytest.fixture
def goal_id(client: TestClient) -> int:
    return client.post("/goals", json={"title": "Run a marathon"}).json()["id"]


@pytest.fixture
def sg_id(client: TestClient, goal_id: int) -> int:
    """A supporting goal in slot 2 of the goal."""
    return client.put(
        f"/goals/{goal_id}/supporting-goals/2", json={"title": "Build endurance"}
    ).json()["id"]


def set_task(client: TestClient, sg_id: int, position: int, **fields) -> int:
    body = {"title": "Run 5k", "duration_minutes": 30, "frequency": "daily"} | fields
    response = client.put(f"/supporting-goals/{sg_id}/tasks/{position}", json=body)
    assert response.status_code == 200
    return response.json()["id"]


def checklist(client: TestClient, day: str) -> dict:
    response = client.get("/checklist", params={"date": day})
    assert response.status_code == 200
    return response.json()


def items_by_id(client: TestClient, day: str) -> dict[int, dict]:
    return {item["task_id"]: item for item in checklist(client, day)["items"]}


def tick(client: TestClient, task_id: int, day: str, count: int = 1):
    return client.put(f"/tasks/{task_id}/completions/{day}", json={"count": count})


def test_daily_task_listed_with_target_1(client: TestClient, goal_id: int, sg_id: int):
    task_id = set_task(client, sg_id, 0, title="Stretch")
    color = client.get(f"/supporting-goals/{sg_id}").json()["color"]

    body = checklist(client, MON)

    assert body["date"] == MON
    assert body["items"] == [
        {
            "task_id": task_id,
            "title": "Stretch",
            "duration_minutes": 30,
            "frequency": "daily",
            "done": 0,
            "target": 1,
            "supporting_goal_id": sg_id,
            "supporting_goal_title": "Build endurance",
            "color": color,
            "goal_id": goal_id,
            "goal_title": "Run a marathon",
        }
    ]


def test_empty_checklist(client: TestClient):
    assert checklist(client, MON) == {"date": MON, "items": [], "progress": []}


def test_days_task_only_on_its_days(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0, frequency="days", weekdays=[2])  # Wednesday

    assert task_id in items_by_id(client, WED)
    assert task_id not in items_by_id(client, MON)


def test_per_day_task_target_is_times_per_day(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0, frequency="per_day", times_per_day=8)
    assert tick(client, task_id, MON, 3).status_code == 200

    item = items_by_id(client, MON)[task_id]
    assert (item["done"], item["target"]) == (3, 8)


def test_tick_and_untick(client: TestClient, sg_id: int, db_session_factory: sessionmaker[Session]):
    task_id = set_task(client, sg_id, 0)

    response = tick(client, task_id, MON)
    assert response.status_code == 200
    assert response.json() == {"task_id": task_id, "date": MON, "count": 1}
    assert items_by_id(client, MON)[task_id]["done"] == 1
    assert items_by_id(client, TUE)[task_id]["done"] == 0  # ticks are per day

    assert tick(client, task_id, MON, 0).json() == {"task_id": task_id, "date": MON, "count": 0}
    assert items_by_id(client, MON)[task_id]["done"] == 0
    with db_session_factory() as db:
        assert db.scalars(select(TaskCompletion)).all() == []  # the row is gone


def test_ticking_twice_updates_the_same_row(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0, frequency="per_day", times_per_day=4)
    tick(client, task_id, MON, 1)
    tick(client, task_id, MON, 2)

    assert items_by_id(client, MON)[task_id]["done"] == 2


@pytest.mark.parametrize(
    ("fields", "count"), [({}, 2), ({"frequency": "per_day", "times_per_day": 8}, 9)]
)
def test_count_over_target_is_422(client: TestClient, sg_id: int, fields: dict, count: int):
    task_id = set_task(client, sg_id, 0, **fields)

    assert tick(client, task_id, MON, count).status_code == 422


def test_negative_count_is_422(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0)

    assert tick(client, task_id, MON, -1).status_code == 422


def test_unknown_task_is_404(client: TestClient):
    response = tick(client, 999, MON)

    assert (response.status_code, response.json()) == (404, {"detail": "Task not found"})


@pytest.mark.parametrize("day", ["2026-13-40", "today", ""])
def test_bad_date_is_422(client: TestClient, sg_id: int, day: str):
    task_id = set_task(client, sg_id, 0)

    assert client.get("/checklist", params={"date": day}).status_code == 422
    if day:  # an empty path segment is a different URL (404), not a bad date
        assert tick(client, task_id, day).status_code == 422


def test_missing_date_is_422(client: TestClient):
    assert client.get("/checklist").status_code == 422


def test_once_task_shows_until_done_then_gone_next_day(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0, frequency="once")

    assert items_by_id(client, MON)[task_id]["done"] == 0
    assert items_by_id(client, TUE)[task_id]["done"] == 0  # still waiting
    tick(client, task_id, TUE)

    assert items_by_id(client, TUE)[task_id]["done"] == 1  # stays, ticked, on the day it's done
    assert task_id not in items_by_id(client, WED)


def test_weekly_done_day_stays_listed_after_new_task_added(client: TestClient, sg_id: int):
    weekly_id = set_task(client, sg_id, 0, frequency="weekly", times_per_week=1)
    assert weekly_id in items_by_id(client, MON)  # an empty week: Monday
    tick(client, weekly_id, MON)

    # A big Monday task would move the weekly task off Monday...
    set_task(client, sg_id, 1, frequency="days", weekdays=[0], duration_minutes=120)
    # ...but it was already done there, so it stays (ticked)...
    assert items_by_id(client, MON)[weekly_id]["done"] == 1
    # ...and, done its 1 time this week, it doesn't show up again.
    assert weekly_id not in items_by_id(client, TUE)


def test_progress_counts_this_week_only(client: TestClient, sg_id: int):
    task_id = set_task(client, sg_id, 0)
    tick(client, task_id, SUN_BEFORE)

    def progress(day: str) -> tuple[int, int]:
        (goal,) = checklist(client, day)["progress"]
        return goal["done"], goal["total"]

    assert progress(SUN_BEFORE) == (1, 7)
    assert progress(MON) == (0, 7)  # a new week starts from zero


def test_progress_rolls_up_per_goal(client: TestClient, goal_id: int, sg_id: int):
    daily = set_task(client, sg_id, 0)  # 7 a week
    water = set_task(client, sg_id, 1, frequency="per_day", times_per_day=3)  # 21 a week
    other_sg = client.put(f"/goals/{goal_id}/supporting-goals/5", json={"title": "Speed"}).json()
    weekly = set_task(client, other_sg["id"], 0, frequency="weekly", times_per_week=2)  # 2
    set_task(client, other_sg["id"], 1, frequency="days", weekdays=[0, 2])  # 2
    old_once = set_task(client, other_sg["id"], 2, frequency="once")
    # Not counted: an empty supporting goal, and a goal with no tasks.
    client.put(f"/goals/{goal_id}/supporting-goals/7", json={"title": "Empty"})
    client.post("/goals", json={"title": "Learn guitar"})

    tick(client, old_once, SUN_BEFORE)  # done last week, so it drops out of this week
    tick(client, daily, MON)
    tick(client, water, MON, 2)
    tick(client, water, TUE, 3)
    tick(client, weekly, MON)

    assert checklist(client, TUE)["progress"] == [
        {
            "goal_id": goal_id,
            "title": "Run a marathon",
            "color": client.get(f"/goals/{goal_id}").json()["color"],
            "done": 7,
            "total": 32,
            "supporting_goals": [
                {
                    "id": sg_id,
                    "title": "Build endurance",
                    "color": client.get(f"/supporting-goals/{sg_id}").json()["color"],
                    "done": 6,
                    "total": 28,
                },
                {
                    "id": other_sg["id"],
                    "title": "Speed",
                    "color": other_sg["color"],
                    "done": 1,
                    "total": 4,
                },
            ],
        }
    ]


def test_clearing_supporting_goal_deletes_completions(
    client: TestClient, goal_id: int, sg_id: int, db_session_factory: sessionmaker[Session]
):
    tick(client, set_task(client, sg_id, 0), MON)

    assert client.delete(f"/goals/{goal_id}/supporting-goals/2").status_code == 204
    with db_session_factory() as db:
        assert db.scalars(select(TaskCompletion)).all() == []
    assert checklist(client, MON)["items"] == []
