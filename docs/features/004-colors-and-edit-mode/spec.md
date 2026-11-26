# 004. Colors and edit mode

- **Status:** In progress
- **Requirements:** R1.5, R1.6 (from [requirements.md](../../product/requirements.md))
- **Branch / PR:** `feature/004-colors-and-edit-mode` / #?

## Problem

Feedback after 003:

- Naming a supporting goal opens a white text box that looks out of place.
  Typing should happen right on the tile, and clicking away saves it.
- Colors were fixed by slot position. Users should get a random, muted color
  per goal and be able to change it, for taste or to give colors a meaning.
- The rename/clear buttons were always visible, which is cluttered. Phones and
  tablets have no hover, and tapping a tile opens it.

## User stories

- As a user, each new goal and supporting goal gets a random color, and I can
  change it from a palette.
- As a user, a supporting goal's tasks show a muted shade of its color, so I
  can tell which goal a task belongs to (the checklist will do the same).
- As a user, I press **Edit** to rename, recolor or clear goals (like editing
  an iPhone home screen), and **Done** to go back.

## Acceptance criteria

- [ ] The primary goal and each supporting goal store a `color`: one of 20
      palette names (`backend/app/palette.py`, mirrored in
      `frontend/src/lib/colors.ts`).
- [ ] The API picks a random color on create. A supporting goal's color is
      different from its primary goal and its siblings.
- [ ] `PATCH /goals/{id}` changes the primary goal's color.
      `PUT /goals/{id}/supporting-goals/{position}` takes an optional `color`;
      leaving it out keeps the current color. Unknown colors get a 422.
- [ ] Existing data keeps its current look (the migration backfills the old
      slot colors and yellow).
- [ ] Tasks show the muted shade of their supporting goal's color.
- [ ] Naming a slot edits the text right on the tile (no box). Enter or
      clicking away saves; Escape cancels.
- [ ] The rename, clear and color buttons only show in edit mode. The **Edit**
      button works the same on laptop and touch screens.

## How the layers connect

| Layer | Change |
|---|---|
| **Database** | `goals.color` and `supporting_goals.color` (`String(20)`). The migration backfills existing rows. |
| **API** | `app/palette.py` holds the palette and `pick_color(taken)`. `GoalRead`, `SupportingGoalRead` and `SupportingGoalDetail` gain `color`. New `PATCH /goals/{id}` with `{color}`. `SupportingGoalSet` gains an optional `color`. |
| **Frontend** | `lib/colors.ts` maps each palette name to a tile class and a muted task class. The goal page gets an Edit/Done toggle, which `SlotTile` uses to show its buttons and a `ColorPicker` swatch grid. |

Example: in edit mode the user clicks a supporting goal's color button and
picks "lavender". `setSupportingGoal(goalId, 2, title, "lavender")` sends
`PUT /goals/1/supporting-goals/2 {"title": "...", "color": "lavender"}`. The
API checks that "lavender" is in the palette, saves it, and returns the
updated supporting goal. The page redraws the tile in its new color, and the
task page shows the muted lavender shade.

## Out of scope

- Renaming or deleting the primary goal.
- Hover-to-reveal buttons (edit mode covers this on every device).
- A free color picker (any hex): it could make text hard to read.

## Open questions

- Fine-tuning the palette shades to match Figma exactly.
