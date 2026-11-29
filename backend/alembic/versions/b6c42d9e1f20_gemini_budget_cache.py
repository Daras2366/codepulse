"""Persist Gemini attempt budgets and recommendation cache.

Revision ID: b6c42d9e1f20
Revises: d4e5f6a7b8c9
"""
from alembic import op
import sqlalchemy as sa

revision = "b6c42d9e1f20"
down_revision = "d4e5f6a7b8c9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("gemini_quota",
        sa.Column("scope", sa.String(10), primary_key=True),
        sa.Column("bucket", sa.String(20), primary_key=True),
        sa.Column("attempts", sa.Integer(), nullable=False))
    op.create_table("coach_recommendation_cache",
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("fingerprint", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("refreshed_at", sa.DateTime(timezone=True), nullable=False))


def downgrade() -> None:
    op.drop_table("coach_recommendation_cache")
    op.drop_table("gemini_quota")
