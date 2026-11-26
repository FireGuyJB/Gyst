"""add goal colors

Revision ID: 625dcad3f4ca
Revises: 2d4eb700355e
Create Date: 2026-11-26 00:38:04.360317

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "625dcad3f4ca"
down_revision: str | Sequence[str] | None = "2d4eb700355e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# The colors slots had before colors were stored, so existing charts look the same.
OLD_SLOT_COLORS = ["rose", "mint", "blue", "peach", "taupe", "indigo", "pink", "sage"]


def upgrade() -> None:
    """Upgrade schema."""
    # A temporary server_default fills existing rows, then it's dropped: the API
    # always sets a color itself.
    with op.batch_alter_table("goals", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("color", sa.String(length=20), nullable=False, server_default="yellow")
        )
    with op.batch_alter_table("supporting_goals", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("color", sa.String(length=20), nullable=False, server_default="rose")
        )

    for position, color in enumerate(OLD_SLOT_COLORS):
        op.execute(
            sa.text("UPDATE supporting_goals SET color = :color WHERE position = :position").params(
                color=color, position=position
            )
        )

    with op.batch_alter_table("goals", schema=None) as batch_op:
        batch_op.alter_column("color", server_default=None)
    with op.batch_alter_table("supporting_goals", schema=None) as batch_op:
        batch_op.alter_column("color", server_default=None)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("supporting_goals", schema=None) as batch_op:
        batch_op.drop_column("color")

    with op.batch_alter_table("goals", schema=None) as batch_op:
        batch_op.drop_column("color")
