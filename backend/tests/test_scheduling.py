"""Tests for the weekly scheduler (feature 003). Weekdays: Monday = 0 ... Sunday = 6."""

from app.scheduling import Occurrence, day_target, schedule_rest_of_week, schedule_week

ALL_DAYS = [0, 1, 2, 3, 4, 5, 6]


def task(id: int, frequency: str, duration: int = 15, **kwargs) -> Occurrence:
    return Occurrence(
        id=id,
        frequency=frequency,
        duration_minutes=duration,
        weekdays=kwargs.get("weekdays", []),
        times_per_week=kwargs.get("times_per_week"),
        times_per_day=kwargs.get("times_per_day"),
    )


def test_daily_is_every_day():
    assert schedule_week([task(1, "daily")]) == {1: ALL_DAYS}


def test_specific_days_kept():
    assert schedule_week([task(1, "days", weekdays=[0, 2, 4])]) == {1: [0, 2, 4]}


def test_per_day_is_every_day():
    assert schedule_week([task(1, "per_day", times_per_day=8)]) == {1: ALL_DAYS}


def test_weekly_on_empty_week_spreads_out():
    # Mon + Thu, not Mon + Tue.
    assert schedule_week([task(1, "weekly", times_per_week=2)]) == {1: [0, 3]}


def test_weekly_avoids_busy_days():
    gym = task(1, "days", duration=60, weekdays=[0, 1, 2, 3, 4])

    result = schedule_week([gym, task(2, "weekly", times_per_week=2)])

    assert result[2] == [5, 6]  # the weekend is free


def test_per_day_counts_times_in_load():
    # Water: 2 min x 8 a day = 16 min every day. Reading Mon-Fri: 15 min.
    # So the weekend (16) is lighter than weekdays (31).
    water = task(1, "per_day", duration=2, times_per_day=8)
    reading = task(2, "days", duration=15, weekdays=[0, 1, 2, 3, 4])

    result = schedule_week([water, reading, task(3, "weekly", times_per_week=1)])

    assert result[3] == [5]


def test_longer_weekly_task_placed_first():
    # The 60-min task is placed first (Monday) even though its id is higher,
    # so the 10-min task goes to the next lightest day.
    short = task(1, "weekly", duration=10, times_per_week=1)
    long = task(2, "weekly", duration=60, times_per_week=1)

    result = schedule_week([short, long])

    assert result == {1: [1], 2: [0]}


def test_rebalances_when_schedule_changes():
    weekly = task(1, "weekly", times_per_week=1)
    assert schedule_week([weekly]) == {1: [0]}

    monday_class = task(2, "days", duration=90, weekdays=[0])
    assert schedule_week([weekly, monday_class])[1] == [1]


def test_deterministic_on_ties():
    tasks = [task(i, "weekly", times_per_week=3) for i in (5, 3, 9)]

    assert schedule_week(tasks) == schedule_week(list(reversed(tasks)))
    assert sorted(schedule_week(tasks)[3]) == schedule_week(tasks)[3]


def test_six_times_a_week():
    assert schedule_week([task(1, "weekly", times_per_week=6)]) == {1: [0, 1, 2, 3, 4, 5]}


def test_empty():
    assert schedule_week([]) == {}


def test_schedule_week_ignores_once_tasks_for_load():
    # A long one-off task adds no load, so the weekly task still lands on Monday.
    tasks = [task(1, "once", 60), task(2, "weekly", times_per_week=1)]
    assert schedule_week(tasks) == {1: [], 2: [0]}


# schedule_rest_of_week (feature 005): weekly tasks already done this week stay
# put; only the remaining times are placed, on today or later.


def test_done_monday_stays_after_rebalance():
    # A heavy Monday task would push the weekly task off Monday (to Tue + Fri)...
    tasks = [task(1, "weekly", times_per_week=2), task(2, "days", 60, weekdays=[0])]
    assert schedule_week(tasks)[1] == [1, 4]
    # ...but it was already done on Monday, so Monday stays.
    days = schedule_rest_of_week(tasks, {1: {0}}, today=2)[1]
    assert days[0] == 0
    assert len(days) == 2 and 2 <= days[1] <= 6


def test_done_all_times_shows_no_more():
    tasks = [task(1, "weekly", times_per_week=2)]
    assert schedule_rest_of_week(tasks, {1: {0, 1}}, today=3) == {1: [0, 1]}


def test_missed_occurrences_dropped_not_piled():
    # 3 a week, nothing done, and it's Sunday: only Sunday is left.
    tasks = [task(1, "weekly", times_per_week=3)]
    assert schedule_rest_of_week(tasks, {}, today=6) == {1: [6]}


def test_new_task_mid_week_only_uses_today_or_later():
    days = schedule_rest_of_week([task(1, "weekly", times_per_week=2)], {}, today=4)[1]
    assert len(days) == 2 and all(4 <= d <= 6 for d in days)


def test_done_days_of_other_weekly_tasks_count_as_load():
    # Task 1 (longer, placed first) should avoid Tuesday, where task 2 was already done.
    tasks = [task(1, "weekly", 30, times_per_week=1), task(2, "weekly", 15, times_per_week=1)]
    assert schedule_rest_of_week(tasks, {2: {1}}, today=1) == {1: [2], 2: [1]}


def test_matches_schedule_week_on_monday_with_nothing_done():
    tasks = [
        task(1, "daily"),
        task(2, "days", 45, weekdays=[1, 3]),
        task(3, "per_day", times_per_day=4),
        task(4, "weekly", 30, times_per_week=3),
        task(5, "weekly", times_per_week=2),
        task(6, "once", 60),
    ]
    assert schedule_rest_of_week(tasks, {}, today=0) == schedule_week(tasks)


def test_day_target():
    assert day_target(task(1, "per_day", times_per_day=8)) == 8
    for frequency in ["daily", "days", "weekly", "once"]:
        assert day_target(task(1, frequency)) == 1
