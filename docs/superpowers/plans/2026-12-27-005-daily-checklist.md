# 005 Daily Checklist + Bottom Nav Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Today tab listing today's tasks from every goal, with ticks saved by date, a "once" frequency, weekly progress, and a bottom nav bar.

**Architecture:** A new `task_completions` table records how many times a task was done on a date. A new pure function in `scheduling.py` works out this week's days *given what's already done* (done weekly occurrences stay put). A new `checklist` router serves today's items and progress and records ticks. The frontend adds `/today` and a `BottomNav` in the root layout.

**Tech Stack:** FastAPI, SQLAlchemy 2, Alembic, pytest; Next.js App Router, React, Tailwind.

**Spec:** `docs/superpowers/specs/2026-12-27-checklist-presets-polish-design.md` (section 005)

## Global Constraints

- Follow `CLAUDE.md`: tests first, `feature/005-daily-checklist`, commit prefixes `feat:`/`test:`/`docs:`, run `make check` before the PR.
- This is the **only** feature in this round that adds a migration.
- No SQLite-only features. Weekdays: Monday = 0 … Sunday = 6; weeks start Monday.
- "Today" is the browser's local date, sent as `YYYY-MM-DD`. The server never guesses a timezone.
- A weekly task shows at most once per day. Missed occurrences are dropped, not piled up.
- `"once"` tasks add no load to any day and get `scheduled_days = []` on chart pages.
- Chart and task pages keep using `this_weeks_schedule()` unchanged.
- Editing a task keeps its completions. Displays use `min(count, target)`.
- Respect `prefers-reduced-motion` for any transition you add.
- Write the docs in the same style as features 001–004: plain words, explaining *why*.

## Review Focus

1. A bad `date` (`2026-13-40`, `today`) → 422, never 500. (Task 3 test)
2. Unticking a weekly task today must not make it vanish under the cursor: the page keeps the items it loaded and only updates counts and progress until it's reloaded. (Task 4, manual check)
3. Week rollover: Sunday's ticks don't count on the next Monday. (Task 2 test)
4. Clearing a task (or its supporting goal) that has completions deletes them, without an FK error. (Task 1 test)
5. `count` above the day's target, or negative → 422. (Task 3 test)

---

### Task 1: TaskCompletion model, migration, "once" frequency

**Files:**
- Modify: `backend/app/models.py`, `backend/app/schemas.py` (`Frequency`, `TaskSet` validator), `backend/app/scheduling.py` (`schedule_week` skips `"once"`)
- Create: `backend/alembic/versions/<rev>_add_task_completions.py` (autogenerate)
- Test: `backend/tests/test_tasks.py`, `backend/tests/test_scheduling.py`

**Interfaces:**
- Produces: `TaskCompletion(id, task_id FK tasks.id, date: Date, count: int)`, unique (`task_id`, `date`), `CheckConstraint("count >= 1")`. `Task.completions` relationship with `cascade="all, delete-orphan"`. `Frequency = Literal["daily", "days", "weekly", "per_day", "once"]`.

- [ ] **Step 1: Write failing tests**
  - `test_once_task_saves_and_has_no_scheduled_days`: PUT a task with `frequency="once"` → 200, `scheduled_days == []`, weekdays/times fields are `[]`/`None`.
  - `test_schedule_week_ignores_once_tasks_for_load`: a `once` 60-min task plus a `weekly` 1× task → the weekly task lands on Monday (0), the once task maps to `[]`.
  - `test_clearing_task_deletes_its_completions`: add a `TaskCompletion` row via `db_session_factory`, DELETE the task slot → 204, and the completions table is empty.
- [ ] **Step 2:** Run `uv run pytest -k "once or completions" -v` → FAIL.
- [ ] **Step 3:** Add the model and relationship, `"once"` to `Frequency`, and `if t.frequency == "once": result[t.id] = []; continue` in `schedule_week`'s fixed loop. Then run `uv run alembic revision --autogenerate -m "add task completions"` and `uv run alembic upgrade head`. Check the migration only creates `task_completions`.
- [ ] **Step 4:** Run `uv run pytest` → all PASS.
- [ ] **Step 5:** Commit: `feat: task completions table and one-off ("once") tasks`.

### Task 2: Freeze-aware scheduling and progress (pure functions)

**Files:**
- Modify: `backend/app/scheduling.py`
- Test: `backend/tests/test_scheduling.py`

**Interfaces:**
- Consumes: `Occurrence`, `schedule_week`, `gap`.
- Produces:
  - `schedule_rest_of_week(tasks: Sequence[Occurrence], done_days: dict[int, set[int]], today: int) -> dict[int, list[int]]`. `done_days` maps task id → weekdays (this week, ≤ `today`) with at least one completion.
  - `day_target(t: Occurrence) -> int` = `times_per_day` for `per_day`, else 1.

Algorithm (the tests don't fully pin this down):
```
loads = [0]*7; fixed tasks (daily/days/per_day) add load exactly like schedule_week; "once" → [].
weekly tasks, sorted (-duration, id):
    kept = sorted(d for d in done_days.get(id, ()) )[:n]      # done days stay put
    for d in kept: loads[d] += duration
    remaining = n - len(kept)
    free = [d for d in range(today, 7) if d not in kept]
    place min(remaining, len(free)) days from `free` with the same key as schedule_week:
        (loads[d], -gap(d, chosen_so_far_including_kept), d)
    result[id] = sorted(kept + placed)
```

- [ ] **Step 1: Write failing tests**
  - `test_done_monday_stays_after_rebalance`: weekly 2×, done on 0, today=2, a new heavy daily task added → result includes 0 and exactly one day in 2..6.
  - `test_done_all_times_shows_no_more`: weekly 2×, done on 0 and 1, today=3 → `[0, 1]`.
  - `test_missed_occurrences_dropped_not_piled`: weekly 3×, nothing done, today=6 → `[6]`.
  - `test_new_task_mid_week_only_uses_today_or_later`: weekly 2×, no done, today=4 → both days in 4..6.
  - `test_matches_schedule_week_on_monday_with_nothing_done`: for a mixed task list, `schedule_rest_of_week(tasks, {}, 0) == schedule_week(tasks)`.
- [ ] **Step 2:** Run `uv run pytest tests/test_scheduling.py -v` → FAIL.
- [ ] **Step 3:** Implement both functions in `scheduling.py`, sharing the fixed-task loop with `schedule_week` (pull it out into a helper rather than copying it).
- [ ] **Step 4:** Run `uv run pytest` → PASS.
- [ ] **Step 5:** Commit: `feat: schedule the rest of the week around completed tasks`.

### Task 3: Checklist API

**Files:**
- Create: `backend/app/routers/checklist.py`
- Modify: `backend/app/schemas.py`, `backend/app/main.py` (include router)
- Test: `backend/tests/test_checklist.py`

**Interfaces:**
- Consumes: `schedule_rest_of_week`, `day_target`, `TaskCompletion`.
- Produces (JSON shapes the frontend uses):
  - `GET /checklist?date=YYYY-MM-DD` (`date: datetime.date` query param) →
    `ChecklistRead { date, items: ChecklistItem[], progress: GoalProgress[] }`
  - `ChecklistItem { task_id, title, duration_minutes, frequency, done, target, supporting_goal_id, supporting_goal_title, color, goal_id, goal_title }`. `color` is the supporting goal's palette name. `done = min(count today, target)`. Items are ordered by goal id, supporting-goal position, task position.
  - `GoalProgress { goal_id, title, color, done, total, supporting_goals: SupportingGoalProgress[] }`, with `SupportingGoalProgress { id, title, color, done, total }`. Weekly totals: daily 7, days `len(weekdays)`, weekly `n`, per_day `7 * times_per_day`, once 1 (only if not done before this week's Monday). `done` = sum over this week (Mon … `date`) of `min(count, day_target)`, capped at total. Only supporting goals with at least one counted task, and goals with at least one such supporting goal, are listed.
  - `PUT /tasks/{task_id}/completions/{date}` body `{ count: int ≥ 0 }` → 200 `{ task_id, date, count }`. `count == 0` deletes the row. `count > day_target` → 422. Unknown task → 404.
  - Today's items: a task is listed if `weekday(date)` is in its `schedule_rest_of_week` days, **or** it's `"once"` and has no completion before `date` (a once task done on `date` still shows, ticked).

- [ ] **Step 1: Write failing tests** (`test_checklist.py`, reuse the fixtures and `set_task` helper pattern from `test_tasks.py`):
  - `test_daily_task_listed_with_target_1`
  - `test_days_task_only_on_its_days` (Wed task: listed on 2026-12-30, not 2026-12-28)
  - `test_per_day_task_target_is_times_per_day`
  - `test_tick_and_untick` (PUT count 1 → done 1; PUT 0 → done 0, row gone)
  - `test_count_over_target_is_422` and `test_negative_count_is_422`
  - `test_unknown_task_is_404`
  - `test_bad_date_is_422` (`/checklist?date=2026-13-40`)
  - `test_once_task_shows_until_done_then_gone_next_day`
  - `test_weekly_done_day_stays_listed_after_new_task_added`
  - `test_progress_counts_this_week_only` (tick Sun 2026-12-27, then GET Mon 2026-12-28 → done 0)
  - `test_progress_rolls_up_per_goal`
- [ ] **Step 2:** Run `uv run pytest tests/test_checklist.py -v` → FAIL.
- [ ] **Step 3:** Implement the router (build `Occurrence`s the way `this_weeks_schedule` does, so move that builder into a shared helper rather than copying it) and the schemas.
- [ ] **Step 4:** Run `uv run pytest && uv run ruff check . && uv run ruff format --check .` → PASS.
- [ ] **Step 5:** Commit: `feat: checklist API (today's tasks, ticks, weekly progress)`.

### Task 4: Frontend: bottom nav, Today page, "once" in the task form

**Files:**
- Create: `frontend/src/components/BottomNav.tsx`, `frontend/src/app/today/page.tsx`
- Modify: `frontend/src/app/layout.tsx`, `frontend/src/lib/api.ts`, `frontend/src/lib/schedule.ts` (`once: "One-off"`), `frontend/src/components/TaskPanel.tsx` (add the "once" option)

**Interfaces:**
- Consumes: the Task 3 JSON shapes.
- Produces in `api.ts`: types `ChecklistItem`, `GoalProgress`, `SupportingGoalProgress`, `Checklist`; `getChecklist(date: string): Promise<Checklist>`; `setCompletion(taskId: number, date: string, count: number): Promise<void>`; `Frequency` gains `"once"`. Add these as a **new block at the end of api.ts** (006 and 007 also edit this file).
- `localDate(): string` helper (in `today/page.tsx` or `lib/`) → `YYYY-MM-DD` from the browser's local time (not `toISOString()`, which is UTC).

- [ ] **Step 1:** `BottomNav` (Client Component, `usePathname`): fixed to the bottom, two links, **Goals** `/` (active on `/`, `/goals/*`, `/supporting-goals/*`) and **Today** `/today`, with `aria-current="page"` on the active one. Render it in `layout.tsx` and add bottom padding to `<body>` so content isn't hidden.
- [ ] **Step 2:** `/today`: load `getChecklist(localDate())`. Group items by goal → supporting goal, colored with `shades(color)` from `lib/colors.ts`. A checkbox for target 1, and a counter (`done / target`, + and − buttons) for target > 1. Progress bars for each goal and supporting goal. An empty state that links to `/`. Loading and error states use the same pattern as `app/page.tsx`. On a tick, PUT, then refetch, but **keep the loaded item list** and update only `done` and `progress` (Review Focus 2).
- [ ] **Step 3:** Add "once" to the frequency choices in `TaskPanel`. `describeSchedule` shows "One-off".
- [ ] **Step 4:** Run `npm run lint && npm run build` → PASS. If you run the app, use `--port 3005` and API port 8005 (set `NEXT_PUBLIC_API_URL` and `CORS_ORIGINS` to match), so you don't collide with the other agents.
- [ ] **Step 5:** Commit: `feat: Today tab with daily checklist and bottom nav`.

### Task 5: Docs and PR

- [ ] Create `docs/features/005-daily-checklist/spec.md` from `_template` (Status: Done, layers table, one request walked end to end).
- [ ] Update `docs/product/requirements.md`: R2.1, R2.2, R2.3, R3.3 → done. R3.1 and R3.2 → note "calendar dropped for now". Add 005 to the `docs/features/README.md` index.
- [ ] `docs/architecture/database.md`: the new table. ADR 0006: add a "Follow-up (005)" section on how done occurrences are frozen.
- [ ] Run `make check` → PASS. Commit `docs: feature 005 spec and docs`, push, and open a PR to `main` using `.github/pull_request_template.md` (fill in "How the layers connect").
