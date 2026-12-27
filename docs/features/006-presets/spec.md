# 006. Presets: ready-made charts and a task library

- **Status:** Done
- **Requirements:** R4.1, R4.2 (from [requirements.md](../../product/requirements.md))
- **Branch / PR:** `feature/006-presets` / #7
- **Design:** [2026-12-27 design](../../superpowers/specs/2026-12-27-checklist-presets-polish-design.md) (section 006)

## Problem

Starting a chart from scratch means typing 1 goal, 8 supporting goals and 64
tasks before Gyst is useful. Most people's goals look alike (get fit, read
more), and so do many tasks (drink water, meditate).

## User stories

- As a new user, I pick a ready-made chart (e.g. "Run a marathon") and get a
  full goal with 8 supporting goals and 64 tasks in one click, which I can
  then change however I like.
- As a user filling in a task, I pick a common task from a library and its
  title, time and how-often are filled in for me. I can still change them
  before saving.

## Acceptance criteria

- [x] 5 ready-made charts, each with exactly 8 supporting goals of exactly 8
      tasks, every task with a realistic duration and a mix of frequencies.
- [x] A library of 42 tasks in 6 categories (Fitness, Health, Learning, Work,
      Home, Mind).
- [x] Every preset and library task is built as a `TaskSet`, so it passes the
      same validation as a task typed in by hand (tested).
- [x] `GET /presets` lists the charts (slug, title, description, no tasks).
- [x] `POST /presets/{slug}/goals` creates the goal, its supporting goals and
      tasks in one commit and returns it (201). Unknown slug: 404.
- [x] Supporting goals in a created chart get 8 different colors, none the
      same as the goal's (from `pick_color`, like hand-made ones).
- [x] The created goal is a normal goal, with no link back to the preset.
- [x] `GET /task-library` returns each library task with its category.
- [x] Home page: **Use a ready-made chart** opens the list; choosing one
      creates the goal and opens it. The cards are disabled while it's being
      created, so a double click makes only one goal.
- [x] Task panel: **Pick from library** opens the library (grouped by
      category, with a search box). Picking a task fills in the form; nothing
      is saved until **Save task**.

## How the layers connect

| Layer | Change |
|---|---|
| **Database** | None. Presets aren't stored: a created chart becomes ordinary `goals`, `supporting_goals` and `tasks` rows. |
| **API** | `app/presets.py` holds the content as plain Python data (`CHARTS`, `TASK_LIBRARY`). `app/routers/presets.py` serves `GET /presets`, `POST /presets/{slug}/goals` and `GET /task-library`. New schemas `PresetSummary` and `LibraryTaskRead`. |
| **Frontend** | `lib/api.ts` gains `listPresets`, `createGoalFromPreset` and `getTaskLibrary`. New components `PresetPicker` (home page) and `TaskLibrary` (inside `TaskPanel`). |

Example: the user clicks **Use a ready-made chart**, then "Learn to play
guitar". `createGoalFromPreset("learn-guitar")` sends
`POST /presets/learn-guitar/goals`. The API finds the chart in `CHARTS`,
builds a `Goal` with 8 `SupportingGoal`s (each with a fresh color) and 64
`Task`s, and commits them together. It returns the goal, and the page goes to
`/goals/{id}`, which loads it like any other goal.

Why the content is Python and not a database table: presets are the same for
everyone and only change when a developer edits them, so code is the simplest
place for them, and building them with `TaskSet` means a typo in a preset
fails the tests instead of reaching a user.

## Out of scope

- User-made presets (saving your own chart as a template).
- Previewing a chart's 64 tasks before creating it.
- One-off ("once") tasks in presets (added by 005 in parallel).

## Open questions

- Should a chart's tasks be lighter overall? A full preset is a lot to do
  each week; users are expected to trim it.
