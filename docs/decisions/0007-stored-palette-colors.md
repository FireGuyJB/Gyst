# 0007. Store each goal's color as a palette name

- **Status:** Accepted
- **Date:** 2026-11-26

## Context

Until now a supporting goal's color came from its slot position, so nothing
was stored. Users now get a random color and can change it (feature 004), so
the color has to be saved.

## Decision

Store a short palette name (e.g. `"rose"`) on `goals` and `supporting_goals`.
The API owns the palette list, picks random colors and rejects unknown names.
The frontend maps each name to a tile shade and a muted shade for tasks.
Tasks store no color: they use their supporting goal's.

## Alternatives considered

- **Keep color by slot:** can't be random or changed.
- **Store a hex code:** allows any color, including ones that make text hard
  to read, and we'd have to compute the muted task shade in code.

## Consequences

- Shades can be adjusted later in one frontend file, with no data migration.
- The palette names live in two places (`backend/app/palette.py` and
  `frontend/src/lib/colors.ts`) and must be kept in sync.
- Removing a palette name later needs a migration to remap rows that use it.
