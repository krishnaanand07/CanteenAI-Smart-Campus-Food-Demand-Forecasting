"""Initial schema: users, food_items, sales, inventory, wastage, forecast_history

Revision ID: 3e1da1381541
Revises: 
Create Date: 2026-11-25 13:04:57.606633

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3e1da1381541'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial CanteenAI relational schema."""
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    op.create_table(
        'food_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('unit_price', sa.Float(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_food_items_category'), 'food_items', ['category'], unique=False)
    op.create_index(op.f('ix_food_items_id'), 'food_items', ['id'], unique=False)
    op.create_index(op.f('ix_food_items_name'), 'food_items', ['name'], unique=False)

    op.create_table(
        'sales_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('food_item_id', sa.Integer(), nullable=False),
        sa.Column('quantity_sold', sa.Integer(), nullable=False),
        sa.Column('unit_price', sa.Float(), nullable=False),
        sa.Column('total_amount', sa.Float(), nullable=False),
        sa.Column('sale_date', sa.Date(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['food_item_id'], ['food_items.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_sales_records_food_item_id'), 'sales_records', ['food_item_id'], unique=False)
    op.create_index(op.f('ix_sales_records_id'), 'sales_records', ['id'], unique=False)
    op.create_index(op.f('ix_sales_records_sale_date'), 'sales_records', ['sale_date'], unique=False)

    op.create_table(
        'inventory_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('food_item_id', sa.Integer(), nullable=False),
        sa.Column('available_quantity', sa.Float(), nullable=False),
        sa.Column('unit', sa.String(length=50), nullable=False),
        sa.Column('last_updated', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['food_item_id'], ['food_items.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('food_item_id'),
    )
    op.create_index(op.f('ix_inventory_items_id'), 'inventory_items', ['id'], unique=False)

    op.create_table(
        'wastage_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('food_item_id', sa.Integer(), nullable=False),
        sa.Column('quantity_wasted', sa.Float(), nullable=False),
        sa.Column('wastage_date', sa.Date(), nullable=False),
        sa.Column('wastage_type', sa.String(length=50), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['food_item_id'], ['food_items.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_wastage_records_food_item_id'), 'wastage_records', ['food_item_id'], unique=False)
    op.create_index(op.f('ix_wastage_records_id'), 'wastage_records', ['id'], unique=False)
    op.create_index(op.f('ix_wastage_records_wastage_date'), 'wastage_records', ['wastage_date'], unique=False)
    op.create_index(op.f('ix_wastage_records_wastage_type'), 'wastage_records', ['wastage_type'], unique=False)

    op.create_table(
        'forecast_history',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('food_item_id', sa.Integer(), nullable=False),
        sa.Column('forecast_date', sa.Date(), nullable=False),
        sa.Column('forecast_horizon', sa.String(length=50), nullable=False),
        sa.Column('predicted_quantity', sa.Float(), nullable=False),
        sa.Column('recommended_prep_quantity', sa.Float(), nullable=False),
        sa.Column('model_identifier', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['food_item_id'], ['food_items.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_forecast_history_food_item_id'), 'forecast_history', ['food_item_id'], unique=False)
    op.create_index(op.f('ix_forecast_history_forecast_date'), 'forecast_history', ['forecast_date'], unique=False)
    op.create_index(op.f('ix_forecast_history_id'), 'forecast_history', ['id'], unique=False)


def downgrade() -> None:
    """Drop all CanteenAI tables."""
    op.drop_index(op.f('ix_forecast_history_id'), table_name='forecast_history')
    op.drop_index(op.f('ix_forecast_history_forecast_date'), table_name='forecast_history')
    op.drop_index(op.f('ix_forecast_history_food_item_id'), table_name='forecast_history')
    op.drop_table('forecast_history')

    op.drop_index(op.f('ix_wastage_records_wastage_type'), table_name='wastage_records')
    op.drop_index(op.f('ix_wastage_records_wastage_date'), table_name='wastage_records')
    op.drop_index(op.f('ix_wastage_records_id'), table_name='wastage_records')
    op.drop_index(op.f('ix_wastage_records_food_item_id'), table_name='wastage_records')
    op.drop_table('wastage_records')

    op.drop_index(op.f('ix_inventory_items_id'), table_name='inventory_items')
    op.drop_table('inventory_items')

    op.drop_index(op.f('ix_sales_records_sale_date'), table_name='sales_records')
    op.drop_index(op.f('ix_sales_records_id'), table_name='sales_records')
    op.drop_index(op.f('ix_sales_records_food_item_id'), table_name='sales_records')
    op.drop_table('sales_records')

    op.drop_index(op.f('ix_food_items_name'), table_name='food_items')
    op.drop_index(op.f('ix_food_items_id'), table_name='food_items')
    op.drop_index(op.f('ix_food_items_category'), table_name='food_items')
    op.drop_table('food_items')

    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
