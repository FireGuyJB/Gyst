"""The /presets and /task-library endpoints (feature 006).

The content itself lives in app/presets.py. This file turns it into API
responses, and copies a chosen chart into the database as a normal goal.
"""

from fastapi import APIRouter, HTTPException, status

from app.db import DbSession
from app.models import Goal, SupportingGoal, Task
from app.palette import pick_color
from app.presets import CHARTS, TASK_LIBRARY
from app.schemas import GoalRead, LibraryTaskRead, PresetSummary

router = APIRouter(tags=["presets"])


@router.get("/presets", response_model=list[PresetSummary])
def list_presets() -> list[PresetSummary]:
    """The ready-made charts, without their tasks."""
    return [PresetSummary(slug=c.slug, title=c.title, description=c.description) for c in CHARTS]


@router.post("/presets/{slug}/goals", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
def create_goal_from_preset(slug: str, db: DbSession) -> Goal:
    """Create a full goal (8 supporting goals x 8 tasks) from a ready-made chart.

    The new goal is a copy with no link back to the preset, so it can be edited
    like any other goal.
    """
    chart = next((c for c in CHARTS if c.slug == slug), None)
    if chart is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Preset not found")

    goal = Goal(title=chart.title, color=pick_color(set()))
    taken = {goal.color}  # so every supporting goal gets its own color
    for sg_position, preset_sg in enumerate(chart.supporting_goals):
        color = pick_color(taken)
        taken.add(color)
        sg = SupportingGoal(position=sg_position, title=preset_sg.title, color=color)
        # TaskSet's field names match the Task columns (as in set_task).
        sg.tasks = [
            Task(position=task_position, **task.model_dump())
            for task_position, task in enumerate(preset_sg.tasks)
        ]
        goal.supporting_goals.append(sg)
    db.add(goal)  # adds the supporting goals and tasks too (cascade)
    db.commit()  # one commit: either all 73 rows are saved, or none are
    db.refresh(goal)
    return goal


@router.get("/task-library", response_model=list[LibraryTaskRead])
def get_task_library() -> list[LibraryTaskRead]:
    """Common tasks, grouped by category, to fill in the task form."""
    return [
        LibraryTaskRead(category=entry.category, **entry.task.model_dump())
        for entry in TASK_LIBRARY
    ]
