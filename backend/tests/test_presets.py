"""Tests for ready-made charts and the task library (feature 006)."""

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
