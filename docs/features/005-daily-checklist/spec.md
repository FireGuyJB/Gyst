# 005. Daily checklist and bottom nav

- **Status:** Done
- **Requirements:** R2.1, R2.2, R2.3, R3.3 (from [requirements.md](../../product/requirements.md))
- **Branch / PR:** `feature/005-daily-checklist` / #9
- **Design:** [2026-12-27 design](../../superpowers/specs/2026-12-27-checklist-presets-polish-design.md) (section 005)

## Problem

Gyst can build a goal → 8 supporting goals → 64 tasks chart, but there's
nothing to do with it day to day. The user needs one place that says "here's
what to do today, from all your goals", lets them tick things off, and shows
how the week is going.

## User stories

- As a user, I want to see **today's tasks from every goal** in one list, so
  I don't have to open each chart.
- As a user, I want to **tick tasks off** (or count them, for "8× a day"
  tasks) and have that remembered.
- As a user, I want to see **progress this week** per supporting goal and per
  primary goal, so I know where I'm falling behind.
- As a user, I want **one-off tasks** ("buy running shoes") that stay on my
  list until I do them.

## Acceptance criteria

- [x] A bottom nav bar on every page: **Goals** (`/`) and **Today** (`/today`),
      with the current tab highlighted. Goal and task pages count as Goals.
- [x] `/today` lists the day's tasks, grouped by goal and supporting goal, in
      the muted shade of the supporting goal's color.
- [x] A checkbox for most tasks; a counter (`3 / 8`, with + and −) for
      "× per day" tasks. Ticks are saved per date.
- [x] A progress bar per primary goal and per supporting goal, for this week.
- [x] An empty state that links to Goals when nothing is on today.
- [x] A fifth frequency, **One-off**, in the task form.
- [x] A weekly task that's been done never moves to another day, and once
      done its N times this week, doesn't show again.
- [x] Bad input is a 422, never a 500: a bad date (`2026-13-40`, `today`), a
      count above the day's target, or a negative count.

## Decisions

- **"Today" is the browser's local date**, sent as `YYYY-MM-DD`. The server
  never guesses a timezone (it doesn't know where the user is).
- **Weeks start on Monday**, like the rest of Gyst (Monday = 0).
- **Ticks are stored as counts per date**: one row per task per day, with how
  many times it was done (1 for most tasks, up to `times_per_day`). No row
  means "not done"; un-ticking deletes the row.
- **Done weekly tasks are frozen** ([ADR 0006](../../decisions/0006-weekly-tasks-scheduled-live.md),
  follow-up). Days a weekly task was done this week stay put; only the
  *remaining* times are placed, and only on today or later.
- **Missed weekly times are dropped, not piled up.** A weekly task shows at
  most once a day (a plain checkbox). If there are fewer days left than times
  remaining, the extras are simply missed.
- **One-off tasks** add no load to any day. They're on the checklist every day
  until ticked, stay (ticked) on the day they were done, and are gone after.
  They're still a normal task slot, so they count toward the 8.
- **Chart and task pages are unchanged**: they keep the plain weekly pattern
  (`schedule_week`). Only `/today` uses the freeze-aware schedule.
- **Editing a task keeps its ticks.** The checklist shows `min(count, target)`,
  so lowering "× per day" just caps what's shown.
- **Progress** is this week's done ÷ scheduled, Monday up to today:

  | Frequency | Total per week |
  |---|---|
  | Every day | 7 |
  | Specific days | number of days picked |
  | × per week | N |
  | × per day | 7 × N |
  | One-off | 1, until the week after it's done |

  Each day counts at most its target, and a task's done never goes above its
  total. Supporting goals with no tasks, and goals with none of those, aren't
  listed.
- **Unticking doesn't reshuffle the page.** After a tick, the page keeps the
  list it loaded and only updates the counts and progress. (Unticking a
  weekly task can move it to a later day; it would be confusing for it to
  vanish under your cursor.) A reload shows the new list.

## How the layers connect

| Layer | Change |
|---|---|
| **Database** | New `task_completions` table (`TaskCompletion`): `id`, `task_id` (→ `tasks`), `date`, `count` (≥ 1). Unique on (`task_id`, `date`). Deleted with its task (ORM cascade, so clearing a task or supporting goal cleans up). `"once"` is a new `frequency` value (no schema change: it's a string column). |
| **Scheduling** | `schedule_rest_of_week(tasks, done_days, today)` in `scheduling.py`: like `schedule_week`, but done weekly days stay put and the rest go on today or later. `schedule_week` is now "the rest of the week, from Monday, with nothing done". `day_target()` says how many times a task is due on one day. |
| **API** | `GET /checklist?date=YYYY-MM-DD` returns `{date, items, progress}`. `PUT /tasks/{task_id}/completions/{date}` with `{count}` sets that day's count (0 deletes it); 404 for an unknown task, 422 if the count is above the day's target. New router `routers/checklist.py`. |
| **Frontend** | `BottomNav` (in the root layout), the `/today` page, `getChecklist` and `setCompletion` in `lib/api.ts`, and "One-off" in `TaskPanel`. |

### One request, end to end: ticking "Stretch"

1. On `/today`, the page already called `GET /checklist?date=2026-12-28`
   (the browser's local date) and drew the list.
2. You tick **Stretch**. The checkbox calls `setCompletion(1, "2026-12-28", 1)`
   in `lib/api.ts`, which sends `PUT /tasks/1/completions/2026-12-28` with
   `{"count": 1}`.
3. FastAPI checks the date is a real date and the count is ≥ 0 (otherwise
   422). `set_completion` in `routers/checklist.py` loads the task (404 if
   missing), checks the count isn't above the task's target for a day (422),
   and inserts or updates the `task_completions` row. Count 0 deletes it.
4. The page calls `GET /checklist` again for the new progress numbers. The
   server loads every task and this week's completions, runs
   `schedule_rest_of_week` to see what's on today, and adds up done ÷ total.
5. The page keeps its list, marks Stretch done, and redraws the progress bars.

## Out of scope

- A calendar view (R3.1, R3.2): dropped for now.
- Changing a tick on a past day (the page only shows today).
- Undoing a one-off task from a later day (once it's done, it's gone).
- The day rolling over while the page is open: reload to see the new day.

## Open questions

- Should past days be viewable or editable (a "yesterday" arrow)?
- Should missed weekly times be shown somewhere ("you missed 1 long run")?
