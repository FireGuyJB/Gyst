"""The daily checklist (feature 005): a day's tasks, ticking them off, and
this week's progress.

"Today" is whatever date the browser sends (the user's local date). The server
never guesses a timezone. Weeks start on Monday.
"""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from app.db import DbSession
from app.models import Goal, Task, TaskCompletion
from app.routers.supporting_goals import to_occurrence
from app.scheduling import day_target, schedule_rest_of_week
from app.schemas import (
    ChecklistItem,
    ChecklistRead,
    CompletionRead,
    CompletionSet,
    GoalProgress,
    SupportingGoalProgress,
)

router = APIRouter(tags=["checklist"])

# Typed as a `date`, so FastAPI turns anything that isn't a real YYYY-MM-DD date
# ("2026-13-40", "today") into a 422 before our code runs.
DayQuery = Annotated[date, Query(alias="date", description="The user's local date, YYYY-MM-DD")]


def weekly_total(t: Task) -> int:
    """How many times a task should be done in a whole week, for progress."""
    match t.frequency:
        case "daily":
            return 7
        case "days":
            return len(t.weekdays)
        case "weekly":
            return t.times_per_week or 0
        case "per_day":
            return 7 * (t.times_per_day or 1)
    return 1  # "once"


@router.get("/checklist", response_model=ChecklistRead)
def get_checklist(day: DayQuery, db: DbSession) -> ChecklistRead:
    """The tasks on `day`, from every goal, and this week's progress."""
    monday = day - timedelta(days=day.weekday())
    # Goals in id order, each with its supporting goals and tasks in slot order,
    # so the checklist comes out in the same order as the charts.
    # shortcut: loads every goal and task on each request; fine for one user, revisit with accounts.
    goals = db.scalars(select(Goal).order_by(Goal.id)).all()
    tasks = [t for g in goals for sg in g.supporting_goals for t in sg.tasks]
    occurrences = {t.id: to_occurrence(t) for t in tasks}

    # This week's ticks so far: Monday up to and including `day`.
    week = db.scalars(select(TaskCompletion).where(TaskCompletion.date.between(monday, day))).all()
    done_today = {c.task_id: c.count for c in week if c.date == day}
    done_days: dict[int, set[int]] = {}  # task id -> weekdays it was done on
    week_done: dict[int, int] = {}  # task id -> times done this week
    for c in week:
        done_days.setdefault(c.task_id, set()).add(c.date.weekday())
        # min(): if the task was edited to fewer times per day, don't over-count.
        target = day_target(occurrences[c.task_id])
        week_done[c.task_id] = week_done.get(c.task_id, 0) + min(c.count, target)

    # The first day each task was done before `day`. Used for one-off tasks:
    # once done, they leave the checklist (and later weeks' progress).
    first_done: dict[int, date] = dict(
        db.execute(
            select(TaskCompletion.task_id, func.min(TaskCompletion.date))
            .where(TaskCompletion.date < day)
            .group_by(TaskCompletion.task_id)
        ).all()
    )

    schedule = schedule_rest_of_week(list(occurrences.values()), done_days, day.weekday())

    items: list[ChecklistItem] = []
    progress: list[GoalProgress] = []
    for goal in goals:
        sg_progress: list[SupportingGoalProgress] = []
        for sg in goal.supporting_goals:
            done = total = 0
            for t in sg.tasks:
                target = day_target(occurrences[t.id])
                is_once = t.frequency == "once"
                if day.weekday() in schedule[t.id] or (is_once and t.id not in first_done):
                    items.append(
                        ChecklistItem(
                            task_id=t.id,
                            title=t.title,
                            duration_minutes=t.duration_minutes,
                            frequency=t.frequency,
                            done=min(done_today.get(t.id, 0), target),
                            target=target,
                            supporting_goal_id=sg.id,
                            supporting_goal_title=sg.title,
                            color=sg.color,
                            goal_id=goal.id,
                            goal_title=goal.title,
                        )
                    )
                if is_once and first_done.get(t.id, monday) < monday:
                    continue  # done in an earlier week: not part of this week
                task_total = weekly_total(t)
                total += task_total
                done += min(week_done.get(t.id, 0), task_total)
            if total:
                sg_progress.append(
                    SupportingGoalProgress(
                        id=sg.id, title=sg.title, color=sg.color, done=done, total=total
                    )
                )
        if sg_progress:
            progress.append(
                GoalProgress(
                    goal_id=goal.id,
                    title=goal.title,
                    color=goal.color,
                    done=sum(p.done for p in sg_progress),
                    total=sum(p.total for p in sg_progress),
                    supporting_goals=sg_progress,
                )
            )

    return ChecklistRead(date=day, items=items, progress=progress)


@router.put("/tasks/{task_id}/completions/{day}", response_model=CompletionRead)
def set_completion(
    task_id: int, day: date, completion_in: CompletionSet, db: DbSession
) -> CompletionRead:
    """Set how many times a task was done on `day`. A count of 0 un-ticks it."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Task not found")
    target = day_target(to_occurrence(task))
    if completion_in.count > target:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"This task can be done at most {target} time(s) a day",
        )

    completion = db.scalar(
        select(TaskCompletion).where(TaskCompletion.task_id == task_id, TaskCompletion.date == day)
    )
    # No row means "not done", so 0 deletes the row instead of storing a 0.
    if completion_in.count == 0:
        if completion is not None:
            db.delete(completion)
    elif completion is None:
        db.add(TaskCompletion(task_id=task_id, date=day, count=completion_in.count))
    else:
        completion.count = completion_in.count
    db.commit()
    return CompletionRead(task_id=task_id, date=day, count=completion_in.count)
