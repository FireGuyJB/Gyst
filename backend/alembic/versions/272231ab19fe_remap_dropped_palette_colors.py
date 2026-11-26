"""remap dropped palette colors

Revision ID: 272231ab19fe
Revises: 625dcad3f4ca
Create Date: 2026-11-26 00:52:46.947619

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "272231ab19fe"
down_revision: str | Sequence[str] | None = "625dcad3f4ca"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Colors dropped from the palette (too close to others), and the nearest kept one.
REMAP = {"lilac": "plum", "slate": "taupe", "cloud": "taupe"}


def upgrade() -> None:
    """Move rows off dropped colors. Data only, no schema change."""
    for table in ("goals", "supporting_goals"):
        for old, new in REMAP.items():
            op.execute(
                sa.text(f"UPDATE {table} SET color = :new WHERE color = :old").params(
                    new=new, old=old
                )
            )


def downgrade() -> None:
    """Nothing to undo: the old colors would still be valid, just not restored."""
