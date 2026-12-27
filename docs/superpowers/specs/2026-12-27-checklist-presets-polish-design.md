# Checklist, presets and UI polish (features 005–007)

- **Date:** 2026-12-27
- **Status:** Draft, awaiting approval

## Intent

Gyst can build a goal → 8 → 64 chart, but the user has nothing to do with it
day to day, and starting a chart from scratch is slow. This update makes the
chart usable (a daily checklist), quicker to start (ready-made charts and a
task library), and nicer to use (animations, plus fixing the primary goal,
which can't be renamed or deleted). The calendar (R3) was considered and
**dropped** for now; the checklist comes first.

## Goals

- **005 Daily checklist + bottom nav** (R2.1, R2.2, R2.3, R3.3)
- **006 Presets:** ready-made charts and a library of common tasks (new requirement R4)
- **007 UI polish:** animations, rename and delete the primary goal (R1.1, R1.5)

## Non-goals

- A calendar view (R3.1, R3.2). Dropped for this round.
- Dark theme (N4), phone layout (N3), accounts.
- User-made presets (saving your own chart as a template).

## Anti-goals

- Ticked tasks moving to another day, or a weekly task appearing again after
  it's been done its N times this week (breaks trust in the checklist).
- Animations that make the app feel slow, or that ignore the OS's
  "reduce motion" setting.
- A new animation or UI library for what CSS can do.

## Approaches (picked: A)

- **A. Three branches built at the same time by three agents, each in its own
  git worktree** (picked). Small PRs that are easy to learn from, and the
  fastest option. Cost: a little merge-conflict cleanup at the end (mostly
  `frontend/src/lib/api.ts`). The user wants all three to finish close together.
- B. One big branch, agents taking turns: no conflicts, but slow and one huge PR.
- C. Build the shared bits (nav, types) first, then A: smaller conflicts, but
  the overlap is too small to be worth the extra step.

## Constraints

- Follow `CLAUDE.md` and `docs/features/README.md`: spec in
  `docs/features/NNN-name/spec.md`, tests written first, model + migration →
  API + tests → UI → docs, branch `feature/NNN-name`, PR with "How the layers
  connect". Run `make check` (ruff, pytest, lint, build) before each PR.
- **Only 005 adds a migration.** 006 and 007 must not, so Alembic never ends
  up with two heads.
- Business rules live in the API (8 supporting goals, 8 tasks each, valid
  frequencies). The frontend only talks to the API.
- Each worktree has its own `backend/gyst.db` (it's git-ignored and built from
  `backend/`), so agents don't share a database. Agents verify with tests and
  `npm run build`; if one runs the dev servers it uses non-default ports.
- Respect `prefers-reduced-motion` everywhere.

---

## 005 Daily checklist + bottom nav

Branch `feature/005-daily-checklist`.

**What the user sees**

- A bottom nav bar on every page (root `layout.tsx`): **Goals** (`/`) and
  **Today** (`/today`). The current tab is highlighted. Page content gets
  enough bottom padding not to hide behind it.

  ```
  ┌──────────────────────────────────────┐
  │  GYST                                │
  │        (page content)                │
  ├──────────────────────────────────────┤
  │     ◉ Goals       ☐ Today            │
  └──────────────────────────────────────┘
  ```

- `/today` lists **today's tasks from all goals**, grouped by supporting goal,
  each task in the muted shade of its supporting goal's color, with a checkbox.
  "× per day" tasks show a counter (e.g. 3 / 8, tap to add one, a way to undo).
- Progress: a bar per supporting goal and per primary goal on `/today`.
- An empty state when nothing is scheduled today, linking to Goals.

**One-off tasks.** A fifth frequency, `"once"`, in the existing task form. A
one-off task appears on the checklist every day until it's ticked; once ticked
it stays (ticked) on the day it was done and doesn't appear on later days.
It's a normal task slot, so it still counts toward the 8 per supporting goal.

**Recording ticks.** New table `task_completions`: `task_id`, `date` (a calendar
date), `count` (how many times done that day; 1 for most tasks, up to
`times_per_day` for "× per day"). Unique on (`task_id`, `date`). Deleting a
task deletes its completions (ORM cascade on `Task`, same pattern as the
existing relationships), so deleting a goal (007) cleans up all the way down.

**Which day is "today".** The browser's local date. The frontend sends it as
`YYYY-MM-DD`; the server never guesses the user's timezone.

**Weekly tasks must not move after they're done** (ADR 0006's consequence).
The rule: for a given date, "× per week" occurrences already done earlier
that week (Monday-based) stay where they were; only the *remaining*
occurrences are placed, and only on the given day or later in the week. A
weekly task that's been done its N times this week doesn't show again. The
exact algorithm is the builder's call (extend `schedule_week` or add a
sibling pure function), with tests for: done Monday then rebalanced; done
all N times; a new task added mid-week. Update ADR 0006 (or add one) to
record how it works.

**Settled edge cases (my calls, from the builder check):**

- *Missed weekly occurrences* don't pile up: a weekly task shows **at most
  once per day** (a plain checkbox, never a counter). If fewer days are left
  in the week than occurrences remaining, the extras are simply missed.
- *Chart and task pages keep the plain weekly pattern* from
  `this_weeks_schedule()` (no date). Only `/today` uses the freeze-aware
  schedule. Keeps 005's changes to existing endpoints at zero.
- *Editing a task keeps its completions as they are.* The checklist shows
  `min(count, target)`, so lowering `times_per_day` just caps the display. No
  new logic in the task PUT.
- *One-off tasks:* they don't add to any day's load in scheduling. Once done,
  they count in the progress of the week they were done in, and drop out
  of later weeks.

**Progress definition (my call).** For the current week: completed
occurrences ÷ scheduled occurrences, per supporting goal and rolled up per
primary goal. "× per day" counts each time. One-off tasks count as 1 until done.

**API (shape is the builder's call, roughly):**

- `GET /checklist?date=YYYY-MM-DD` → today's items (task, supporting goal
  title + color, goal title, done count, target count) and the progress numbers.
- `PUT /tasks/{task_id}/completions/{date}` with `{count}` to set the count
  (0 removes it). Validate: count ≤ the task's target for that day; 404 for an
  unknown task.

Docs: spec 005, requirements R2.1/R2.2/R2.3/R3.3 status, `architecture/database.md`
(new table), ADR 0006 follow-up.

## 006 Presets: ready-made charts and task library

Branch `feature/006-presets`. No migration.

**Ready-made charts.** About 5 complete charts (e.g. run a marathon, learn
guitar, get fit, launch a side project, read more), each with a primary goal,
8 supporting goals and 8 tasks per supporting goal (64), every task with a
sensible duration and frequency. The content lives in the backend as plain
Python data (e.g. `backend/app/presets.py`), written by the builder.

- The home page offers "Start blank" or "Use a ready-made chart". Picking one
  shows the list (title + short description); choosing one creates a full
  goal and opens it. Colors come from `pick_color` as usual.
- API: `GET /presets` (list without the 64 tasks is fine), and a POST that
  creates a goal from a preset and returns it. The created goal is a normal
  goal: fully editable afterwards, no link back to the preset.

**Task library.** About 30–50 common tasks (title, duration, frequency and its
fields), grouped by a few categories (fitness, learning, health, work, home…).

- In the task form (`TaskPanel`), when filling a slot, a "Pick from library"
  option fills in title, duration and frequency; the user can still change
  them before saving.
- API: `GET /task-library`. Validated through the same `TaskSet` rules, so a
  library entry can never be an invalid task (a test checks every preset task
  and every library task passes `TaskSet`).

Don't use the `"once"` frequency in preset content (it's added by 005 in parallel).

Docs: spec 006, add **R4 Presets** to requirements, architecture docs.

## 007 UI polish: animations and primary goal fixes

Branch `feature/007-ui-polish`. No migration.

**Primary goal fixes.**

- Rename: `PATCH /goals/{id}` accepts an optional `title` as well as the
  optional `color` (at least one required), using the same title rules.
- Delete: `DELETE /goals/{id}` (204; 404 if missing). Deletes its supporting
  goals and tasks through the existing ORM cascades.
- UI: in the goal page's edit mode, the center (primary goal) tile can be
  renamed and deleted, like the supporting goals. Delete asks for
  confirmation, then goes back home.

**Animations** (CSS transitions and Tailwind's built-in animation utilities;
any keyframes go in `globals.css`; no new dependency):

- Tiles lift or grow slightly on hover and press.
- Pages and grids fade or slide in when they appear (tiles can stagger).
- The task panel and color picker open and close smoothly.
- Edit mode switching on and off is animated (e.g. a gentle wiggle or the
  controls fading in, like the iPhone home screen).
- All of it is turned off under `prefers-reduced-motion`.

**General cleanup (builder's call, keep it modest):** consistent spacing,
button styles and focus rings across pages; fix any rough edges found on the
way. Don't restructure pages that 005 and 006 are also changing (home page
layout, `TaskPanel` structure) beyond class names, to keep merges small.

Docs: spec 007, R1.1/R1.5 status, `designs.md` note on motion.

---

## Coordination

1. Commit this design on its own branch and merge it first, so all three
   branches start from it.
2. Start three agents at once, one per feature, each in its own worktree from
   `main`. Each opens its own PR.
3. Review each PR, then merge in the order **005 → 006 → 007**, rebasing the
   next onto `main` and fixing conflicts each time. 005 goes first because it
   carries the only migration and the nav that the others render under.
4. After the last merge, run `make check` on `main` and click through the app.

The implementation plan covers these coordination steps as well as the three features.

## Left to the builder

- Exact API paths and response field names (stay close to the above).
- The weekly-freeze algorithm, within the rule and tests above.
- Preset and library content.
- Exact animations, durations and easing.
- Component structure for the checklist page and nav.
