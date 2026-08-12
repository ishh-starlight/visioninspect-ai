"""
Shared PostgreSQL enum types and Python enum classes.

Alembic migrations create these types explicitly; models use create_type=False
so SQLAlchemy never emits duplicate CREATE TYPE statements.
"""

import enum

from sqlalchemy.dialects.postgresql import ENUM


class InspectionStatus(str, enum.Enum):
    pending = "pending"
    passed = "passed"
    failed = "failed"
    needs_review = "needs_review"


# PostgreSQL native enum — DDL is managed by Alembic, not metadata.create_all()
inspection_status_pg_enum = ENUM(
    InspectionStatus,
    name="inspection_status",
    create_type=False,
    values_callable=lambda enum_cls: [member.value for member in enum_cls],
)
