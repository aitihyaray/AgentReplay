"""project members with roles

Revision ID: 0010_project_members
Revises: 0009_test_result_execution_id
Create Date: 2026-12-05

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0010_project_members"
down_revision: Union[str, None] = "0009_test_result_execution_id"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "project_members",
        sa.Column(
            "project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("project_id", "email"),
    )
    op.create_index("ix_project_members_email", "project_members", ["email"])
    op.execute("ALTER TABLE project_members ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.drop_table("project_members")
