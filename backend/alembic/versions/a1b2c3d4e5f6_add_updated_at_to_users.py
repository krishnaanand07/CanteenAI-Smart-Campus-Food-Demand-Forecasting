"""Add updated_at column to users table

Revision ID: a1b2c3d4e5f6
Revises: 3e1da1381541
Create Date: 2026-11-26 21:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '3e1da1381541'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add updated_at column to users and ensure inventory index parity."""
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    user_columns = {col["name"] for col in inspector.get_columns("users")}
    if "updated_at" not in user_columns:
        op.add_column(
            "users",
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.now(),
                nullable=False,
            ),
        )

    inv_indexes = {idx["name"] for idx in inspector.get_indexes("inventory_items")}
    if "ix_inventory_items_food_item_id" not in inv_indexes:
        op.create_index(
            op.f("ix_inventory_items_food_item_id"),
            "inventory_items",
            ["food_item_id"],
            unique=True,
        )


def downgrade() -> None:
    """Revert schema parity additions."""
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    inv_indexes = {idx["name"] for idx in inspector.get_indexes("inventory_items")}
    if "ix_inventory_items_food_item_id" in inv_indexes:
        op.drop_index(op.f("ix_inventory_items_food_item_id"), table_name="inventory_items")

    user_columns = {col["name"] for col in inspector.get_columns("users")}
    if "updated_at" in user_columns:
        op.drop_column("users", "updated_at")
