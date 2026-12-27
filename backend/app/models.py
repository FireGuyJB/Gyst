"""Database models (tables) live here, one class per table.

Alembic picks up every model here automatically, because alembic/env.py
imports this module. After adding or changing a model, run:

    uv run alembic revision --autogenerate -m "describe the change"
    uv run alembic upgrade head
"""

from datetime import date, datetime

from sqlalchemy import (
    JSON,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Goal(Base):
    """A primary goal, e.g. "Run a marathon". One row in the `goals` table.

    Its 8 supporting goals hang off it (feature 002).
    """

    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    color: Mapped[str] = mapped_column(String(20))  # a name from app/palette.py
    # server_default: the *database* fills this in on INSERT, so every row gets a
    # timestamp even if it's inserted outside our Python code.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # goal.supporting_goals gives this goal's supporting goals, in slot order.
    # cascade: deleting a goal (or removing one from this list) deletes the row.
    # SQLAlchemy does this itself, so it behaves the same on SQLite and Postgres.
    supporting_goals: Mapped[list["SupportingGoal"]] = relationship(
        back_populates="goal",
        cascade="all, delete-orphan",
        order_by="SupportingGoal.position",
    )


class SupportingGoal(Base):
    """One of the 8 pillars around a primary goal, e.g. "Build endurance".

    `position` is its slot in the 3x3 grid, 0-7 clockwise from the top-left.
    Its `color` is a palette name (app/palette.py); its tasks use a muted shade of it.
    """

    __tablename__ = "supporting_goals"
    __table_args__ = (
        # One supporting goal per slot. This is what makes "at most 8" true.
        UniqueConstraint("goal_id", "position"),
        CheckConstraint("position BETWEEN 0 AND 7", name="position_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    goal_id: Mapped[int] = mapped_column(ForeignKey("goals.id"))
    position: Mapped[int]
    title: Mapped[str] = mapped_column(String(200))
    color: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    goal: Mapped[Goal] = relationship(back_populates="supporting_goals")
    # Its 8 tasks, in slot order. Clearing this supporting goal deletes them.
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="supporting_goal",
        cascade="all, delete-orphan",
        order_by="Task.position",
    )


class Task(Base):
    """One of the 8 tasks around a supporting goal, e.g. "Run 5k".

    How often it happens is stored as plain columns (not free text), so the
    checklist can work with it directly. Which of the columns are used depends
    on `frequency`:

    - "daily":   every day.
    - "days":    on `weekdays` (a list like [0, 2, 4] = Mon, Wed, Fri).
    - "weekly":  `times_per_week` times. Gyst picks the days (app/scheduling.py).
    - "per_day": every day, `times_per_day` times (e.g. drink water 8x).
    - "once":    a one-off. On the checklist every day until it's done (feature 005).
    """

    __tablename__ = "tasks"
    __table_args__ = (
        UniqueConstraint("supporting_goal_id", "position"),
        CheckConstraint("position BETWEEN 0 AND 7", name="position_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    supporting_goal_id: Mapped[int] = mapped_column(ForeignKey("supporting_goals.id"))
    position: Mapped[int]
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(2000), default="")
    duration_minutes: Mapped[int]
    frequency: Mapped[str] = mapped_column(String(20))
    # JSON works the same on SQLite and Postgres.
    weekdays: Mapped[list[int]] = mapped_column(JSON, default=list)
    times_per_week: Mapped[int | None]
    times_per_day: Mapped[int | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    supporting_goal: Mapped[SupportingGoal] = relationship(back_populates="tasks")
    # Every day it was ticked off. Clearing the task deletes these too.
    completions: Mapped[list["TaskCompletion"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )


class TaskCompletion(Base):
    """How many times a task was done on one calendar date (feature 005).

    `count` is 1 for most tasks, up to `times_per_day` for "x per day" tasks.
    A day with nothing done has no row at all (count 0 means "delete the row").
    `date` is the user's local date, as the browser sends it.
    """

    __tablename__ = "task_completions"
    __table_args__ = (
        # One row per task per day; ticking again updates `count`.
        UniqueConstraint("task_id", "date"),
        CheckConstraint("count >= 1", name="count_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"))
    date: Mapped[date] = mapped_column(Date)
    count: Mapped[int]

    task: Mapped[Task] = relationship(back_populates="completions")
