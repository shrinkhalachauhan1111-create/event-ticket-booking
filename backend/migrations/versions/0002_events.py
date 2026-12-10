"""events

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-10
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from booking.db.types import Money, UTCDateTime

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CATEGORIES = ("concert", "conference", "sports", "theatre", "other")


def upgrade() -> None:
    op.create_table(
        "events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("venue", sa.String(length=120), nullable=False),
        sa.Column("category", sa.Enum(*CATEGORIES, name="category", native_enum=False, length=20), nullable=False),
        sa.Column("starts_at", UTCDateTime(), nullable=False),
        sa.Column("price", Money(), nullable=False),
        sa.Column("seats_available", sa.Integer(), nullable=False),
        sa.Column("created_at", UTCDateTime(), nullable=False),
        sa.Column("updated_at", UTCDateTime(), nullable=False),
        sa.CheckConstraint("seats_available >= 0", name="ck_events_seats_non_negative"),
        sa.CheckConstraint("price >= 0", name="ck_events_price_non_negative"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_events_code", "events", ["code"], unique=True)
    op.create_index("ix_events_venue", "events", ["venue"])
    op.create_index("ix_events_category", "events", ["category"])
    op.create_index("ix_events_starts_at", "events", ["starts_at"])


def downgrade() -> None:
    for index in ("ix_events_starts_at", "ix_events_category", "ix_events_venue", "ix_events_code"):
        op.drop_index(index, table_name="events")
    op.drop_table("events")
