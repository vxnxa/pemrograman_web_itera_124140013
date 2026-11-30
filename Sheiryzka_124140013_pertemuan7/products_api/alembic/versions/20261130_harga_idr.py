"""Rename product price to integer IDR.

Revision ID: 20261130_harga_idr
Revises: 20261121_products
Create Date: 2026-11-30

The previous tutorial seed used USD-like demo amounts. This migration changes
those legacy values to integer rupiah using a fixed classroom conversion factor
of IDR 16,000 per old price unit; use a proper accounting migration for real data.
"""
from alembic import op
import sqlalchemy as sa


revision = "20261130_harga_idr"
down_revision = "20261121_products"
branch_labels = None
depends_on = None


_CONVERSION_FACTOR = 16000


def upgrade():
    op.execute(
        f"UPDATE products SET price = ROUND(price * {_CONVERSION_FACTOR})"
    )
    with op.batch_alter_table("products") as batch_op:
        batch_op.alter_column(
            "price",
            new_column_name="harga_idr",
            existing_type=sa.Float(),
            type_=sa.BigInteger(),
            existing_nullable=False,
            postgresql_using="ROUND(price)::BIGINT",
        )


def downgrade():
    op.execute(
        f"UPDATE products SET harga_idr = ROUND(harga_idr / {_CONVERSION_FACTOR})"
    )
    with op.batch_alter_table("products") as batch_op:
        batch_op.alter_column(
            "harga_idr",
            new_column_name="price",
            existing_type=sa.BigInteger(),
            type_=sa.Float(),
            existing_nullable=False,
        )
