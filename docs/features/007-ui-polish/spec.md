# 007. UI polish: animations, rename and delete the primary goal

- **Status:** Done
- **Requirements:** R1.1, R1.5 (from [requirements.md](../../product/requirements.md))
- **Branch / PR:** `feature/007-ui-polish` / #8
- **Design:** [2026-12-27 design](../../superpowers/specs/2026-12-27-checklist-presets-polish-design.md) (section 007)

## Problem

- A primary goal can't be renamed or deleted: a typo or an abandoned goal
  stays forever.
- The app works, but everything appears and changes instantly, which feels
  abrupt, and buttons and focus styles differ from page to page.

## User stories

- As a user, in edit mode I can rename my primary goal right on its tile,
  like a supporting goal.
- As a user, in edit mode I can delete a primary goal I've given up on,
  after confirming, and land back on the home page.
- As a user, the app feels smooth: tiles respond to hover and press, pages and
  grids ease in, and edit mode visibly "wiggles".
- As a user who turned on "reduce motion" in my OS, nothing animates.

## Acceptance criteria

- [x] `PATCH /goals/{id}` takes an optional `title` and an optional `color`
      (at least one). The title is trimmed and must be 1-200 characters, as on
      create. An empty body `{}` or a blank title gets a 422.
- [x] `DELETE /goals/{id}` returns 204 (404 if missing) and also deletes the
      goal's supporting goals and their tasks.
- [x] In edit mode the center tile shows a rename (click the title), a color
      and a delete (✕) button. Enter or clicking away saves a rename; Escape
      cancels.
- [x] Delete asks for confirmation. Cancelling changes nothing; confirming
      deletes and goes back to `/`.
- [x] Tiles lift on hover and shrink slightly when pressed. Grids and the
      home page's goals fade in one after another. Pages fade in. The color
      picker and task panel pop open. Tiles wiggle in edit mode, and their
      corner buttons fade in.
- [x] Under `prefers-reduced-motion: reduce` all animations and transitions
      are effectively off.
- [x] Primary and secondary buttons share one style (`btn-primary`,
      `btn-secondary`), and every link, button and input shows a focus ring
      when reached with the keyboard.
- [x] No migration and no new dependency.

## How the layers connect

| Layer | Change |
|---|---|
| **Database** | None. Deleting relies on the cascades already on `Goal.supporting_goals` and `SupportingGoal.tasks` (`cascade="all, delete-orphan"`). |
| **API** | `GoalUpdate` now has optional `title` and `color`, and a validator that rejects a body with neither. `PATCH /goals/{id}` applies whichever are set. New `DELETE /goals/{id}` → 204. |
| **Frontend** | `lib/api.ts`: `updateGoalColor` became `updateGoal(id, {title?, color?})`, plus a new `deleteGoal(id)`. The goal page's center tile is now a small `CenterTile` component with rename, color and delete in edit mode. Animations are keyframes in `globals.css`, exposed as Tailwind classes (`animate-fade-in`, `animate-fade-in-up`, `animate-pop`, `animate-wiggle`). |

Example: in edit mode the user clicks the ✕ on "Run a marathon" and
confirms. `deleteGoal(1)` sends `DELETE /goals/1`. The API loads the goal,
calls `db.delete(goal)`, and SQLAlchemy deletes its tasks, then its supporting
goals, then the goal itself, in one commit. The API answers 204, and the page
calls `router.push("/")`, which shows the home page without that goal.

Why animations are CSS only: the browser runs CSS animations itself, with no
JavaScript per frame, and the OS "reduce motion" setting is one media query
(`@media (prefers-reduced-motion: reduce)` in `globals.css`). An animation
library would add a dependency for things CSS already does.

## Out of scope

- Animating things as they **close** (the color picker and task panel just
  disappear). That needs them to stay on screen until the animation ends,
  which means extra state and timers in each component.
- An "undo" after deleting a goal.
- A description field for the primary goal (R1.1 mentions an optional one).

## Open questions

- Should deleting be harder for a goal with many tasks (e.g. type its name)?
