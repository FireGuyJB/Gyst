"""The color palette for goals (ADR 0007).

Colors are stored by name. The frontend turns each name into its shades in
frontend/src/lib/colors.ts, so keep the two lists in sync.
"""

import random
from typing import Literal

PALETTE = (
    # Ordered by hue, the order the frontend's picker shows them in.
    "yellow", "apricot", "peach", "coral", "rose", "pink", "orchid", "plum", "lavender",
    "indigo", "periwinkle", "blue", "aqua", "mint", "jade", "fern", "sage", "taupe",
)  # fmt: skip

# A field typed `Color` only accepts a name from PALETTE (anything else is a 422).
Color = Literal[PALETTE]


def pick_color(taken: set[str]) -> str:
    """A random palette color not in `taken`, or any color if all are taken."""
    free = [c for c in PALETTE if c not in taken]
    return random.choice(free or PALETTE)
