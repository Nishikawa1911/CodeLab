"""teacher grading fields on submissions (teacher cabinet module)

Revision ID: d8b2e6a0f713
Revises: c3f7a1d9e204
Create Date: 2026-12-08 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d8b2e6a0f713"
down_revision: Union[str, None] = "c3f7a1d9e204"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("submissions", sa.Column("teacher_feedback", sa.Text(), nullable=True))
    op.add_column(
        "submissions",
        sa.Column("graded_by_teacher", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("submissions", "graded_by_teacher")
    op.drop_column("submissions", "teacher_feedback")
