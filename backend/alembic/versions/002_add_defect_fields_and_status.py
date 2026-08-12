"""Add product_category, raw_class_name, bounding box fields to defects and needs_review status to enum

Revision ID: 002_add_defect_fields
Revises: 001_initial
Create Date: 2026-08-12

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "002_add_defect_fields"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to defects table
    op.add_column("defects", sa.Column("product_category", sa.String(length=100), nullable=True))
    op.add_column("defects", sa.Column("raw_class_name", sa.String(length=150), nullable=True))
    op.add_column("defects", sa.Column("bbox_x_min", sa.Float(), nullable=True))
    op.add_column("defects", sa.Column("bbox_y_min", sa.Float(), nullable=True))
    op.add_column("defects", sa.Column("bbox_x_max", sa.Float(), nullable=True))
    op.add_column("defects", sa.Column("bbox_y_max", sa.Float(), nullable=True))

    # Add 'needs_review' enum value to inspection_status postgres enum type
    op.execute("ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'needs_review'")


def downgrade() -> None:
    op.drop_column("defects", "bbox_y_max")
    op.drop_column("defects", "bbox_x_max")
    op.drop_column("defects", "bbox_y_min")
    op.drop_column("defects", "bbox_x_min")
    op.drop_column("defects", "raw_class_name")
    op.drop_column("defects", "product_category")
