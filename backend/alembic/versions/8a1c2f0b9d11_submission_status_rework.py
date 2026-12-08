"""submission status rework (judge-style) + execution_time_ms

Revision ID: 8a1c2f0b9d11
Revises: 52f6e90c60af
Create Date: 2026-12-08 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8a1c2f0b9d11"
down_revision: Union[str, None] = "52f6e90c60af"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Ескі → жаңа статус сәйкестігі (деректер жоғалмас үшін)
_OLD_TO_NEW = {
    "PENDING": "PENDING",
    "RUNNING": "PENDING",
    "SUCCESS": "ACCEPTED",
    "FAILED": "WRONG_ANSWER",
    "ERROR": "RUNTIME_ERROR",
}


def upgrade() -> None:
    # 1) execution_time_ms бағанын қосу
    op.add_column("submissions", sa.Column("execution_time_ms", sa.Integer(), nullable=True))

    # 2) ескі enum-ды уақытша TEXT-ке түрлендіріп, мәндерді жаңа атаулармен
    #    ауыстырамыз, содан соң жаңа enum типін жасап, бағанды соған қайта
    #    кастуем — PostgreSQL-де enum мәндерін қауіпсіз ауыстырудың стандартты тәсілі.
    op.execute("ALTER TABLE submissions ALTER COLUMN status TYPE VARCHAR(32) USING status::text")

    for old, new in _OLD_TO_NEW.items():
        op.execute(f"UPDATE submissions SET status = '{new}' WHERE status = '{old}'")

    op.execute("DROP TYPE submission_status")

    new_enum = sa.Enum(
        "PENDING",
        "ACCEPTED",
        "WRONG_ANSWER",
        "RUNTIME_ERROR",
        "TIME_LIMIT_EXCEEDED",
        "COMPILATION_ERROR",
        name="submission_status",
    )
    new_enum.create(op.get_bind())

    op.execute(
        "ALTER TABLE submissions ALTER COLUMN status TYPE submission_status USING status::submission_status"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE submissions ALTER COLUMN status TYPE VARCHAR(32) USING status::text")

    _NEW_TO_OLD = {
        "PENDING": "PENDING",
        "ACCEPTED": "SUCCESS",
        "WRONG_ANSWER": "FAILED",
        "RUNTIME_ERROR": "ERROR",
        "TIME_LIMIT_EXCEEDED": "ERROR",
        "COMPILATION_ERROR": "ERROR",
    }
    for new, old in _NEW_TO_OLD.items():
        op.execute(f"UPDATE submissions SET status = '{old}' WHERE status = '{new}'")

    op.execute("DROP TYPE submission_status")

    old_enum = sa.Enum("PENDING", "RUNNING", "SUCCESS", "FAILED", "ERROR", name="submission_status")
    old_enum.create(op.get_bind())
    op.execute(
        "ALTER TABLE submissions ALTER COLUMN status TYPE submission_status USING status::submission_status"
    )

    op.drop_column("submissions", "execution_time_ms")
