# Requirements

A living document. Each requirement gets an ID so feature specs and PRs can
reference it (e.g. "implements R2.1"). Status: `planned` → `in progress` → `done`.

## R1. Goal chart (Harada structure)

| ID | Requirement | Status |
|---|---|---|
| R1.1 | A user can create a **primary goal** with a title (and optional description). | done (title only: [001](../features/001-walking-skeleton/spec.md); renamed and deleted in [007](../features/007-ui-polish/spec.md). No description field yet) |
| R1.2 | Each primary goal has exactly **8 supporting goals** (slots), which the user fills in. | done ([002](../features/002-supporting-goals/spec.md); partly filled grids allowed) |
| R1.3 | Each supporting goal has exactly **8 tasks** (slots), for 64 per primary goal. | done ([003](../features/003-tasks/spec.md); partly filled allowed) |
| R1.4 | The user navigates the chart as nested **3×3 grids**: primary goal → its 8 supporting goals → a supporting goal's 8 tasks (see [designs.md](designs.md)). | done (002, 003) |
| R1.6 | The primary goal and each supporting goal get a random color from a 18-color palette, which the user can change. Tasks use a muted shade of their supporting goal's color (in the checklist too). | done ([004](../features/004-colors-and-edit-mode/spec.md); exact Figma shades still to match) |
| R1.5 | The user can edit or clear any goal or task. | done (supporting goals and tasks via the Edit button in 004; the primary goal's title and delete in [007](../features/007-ui-polish/spec.md)) |

## R2. Checklist

| ID | Requirement | Status |
|---|---|---|
| R2.1 | Tasks appear in a checklist the user can mark done or not done. Each task shows the muted shade of its supporting goal's color, so you can tell which goal it's for. | done ([005](../features/005-daily-checklist/spec.md)) |
| R2.2 | Tasks can be one-off or **recurring** (e.g. daily, specific weekdays) to build routines. | done (routines in 003: every day, specific days, × per week auto-placed, × per day; one-off tasks in [005](../features/005-daily-checklist/spec.md)) |
| R2.3 | The checklist shows progress per supporting goal and for the primary goal. | done ([005](../features/005-daily-checklist/spec.md), for the current week) |

## R3. Calendar

| ID | Requirement | Status |
|---|---|---|
| R3.1 | Tasks can be scheduled on dates (and, for recurring tasks, on a pattern). | planned (calendar dropped for now; weekday patterns exist since 003) |
| R3.2 | A calendar view shows what's scheduled for each day/week. | planned (calendar dropped for now) |
| R3.3 | A "today" view shows the day's tasks to check off. | done ([005](../features/005-daily-checklist/spec.md): the Today tab) |

## R4. Presets

| ID | Requirement | Status |
|---|---|---|
| R4.1 | Ready-made charts: pick one to create a full goal (8 supporting goals, 64 tasks), editable like any other. | done (006) |
| R4.2 | A task library of common tasks that fills in the task form. | done (006) |

## Non-functional

| ID | Requirement | Status |
|---|---|---|
| N1 | Local development uses SQLite; production will use PostgreSQL with no code rewrites (see [ADR 0003](../decisions/0003-sqlite-first.md)). | done |
| N2 | Every PR passes automated lint, test, and build checks. | done |
| N3 | **Website, laptop-first:** designed for laptop/desktop screens first. Pages must not break on phones; a polished phone layout comes later (see [ADR 0004](../decisions/0004-web-app-laptop-first.md)). | planned |
| N4 | Light and dark themes. | planned |

## Open questions

- **Accounts:** do users sign in from the start, or is v1 single-user/local?
- **Multiple goals:** can a user have more than one primary goal at a time?
- **Recurrence rules:** how flexible (daily/weekly only, or "every 3 days")?
- **Partially filled charts:** can a user start using the checklist before all 64 tasks are filled? (Likely yes.)
- **Calendar screen** isn't designed yet. The checklist is the Today tab in the bottom nav (005).
