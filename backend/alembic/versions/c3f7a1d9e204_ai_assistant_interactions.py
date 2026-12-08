"""ai_interactions table (AI Programming Assistant module)

Revision ID: c3f7a1d9e204
Revises: 8a1c2f0b9d11
Create Date: 2026-12-08 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "c3f7a1d9e204"
down_revision: Union[str, None] = "8a1c2f0b9d11"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "ai_interactions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("task_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tasks.id"), nullable=True),
        sa.Column("mode", sa.String(length=32), nullable=False),
        sa.Column("language", sa.String(length=32), nullable=True),
        sa.Column("question", sa.Text(), nullable=True),
        sa.Column("code_snapshot", sa.Text(), nullable=True),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column("is_mock", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_ai_interactions_user_id", "ai_interactions", ["user_id"])
    op.create_index("ix_ai_interactions_task_id", "ai_interactions", ["task_id"])
    # Rate-limit сұранысы (соңғы 1 сағат, белгілі пайдаланушы) дәл осы индексті қолданады
    op.create_index("ix_ai_interactions_created_at", "ai_interactions", ["created_at"])
    op.create_index("ix_ai_interactions_user_created", "ai_interactions", ["user_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_ai_interactions_user_created", table_name="ai_interactions")
    op.drop_index("ix_ai_interactions_created_at", table_name="ai_interactions")
    op.drop_index("ix_ai_interactions_task_id", table_name="ai_interactions")
    op.drop_index("ix_ai_interactions_user_id", table_name="ai_interactions")
    op.drop_table("ai_interactions")
