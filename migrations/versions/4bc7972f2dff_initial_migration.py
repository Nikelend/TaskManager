"""initial migration

Revision ID: 4bc7972f2dff
Revises: 
Create Date: 2026-11-28 18:06:54.955092

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4bc7972f2dff'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    # Створюємо PostgreSQL Enum типи
    op.execute("DROP TYPE IF EXISTS taskstatus")
    
    task_status = sa.Enum(
        "pending",
        "in_progress",
        "completed",
        name="taskstatus"
    )

    priority = sa.Enum(
        "low",
        "medium",
        "high",
        name="priority"
    )

    task_status.create(op.get_bind(), checkfirst=False)
    priority.create(op.get_bind(), checkfirst=True)

    # Перетворюємо колонки VARCHAR на Enum
    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.VARCHAR(length=20),
        type_=task_status,
        postgresql_using="status::taskstatus",
        existing_nullable=False,
    )

    op.alter_column(
        "tasks",
        "priority",
        existing_type=sa.VARCHAR(length=20),
        type_=priority,
        postgresql_using="priority::priority",
        existing_nullable=False,
    )


def downgrade() -> None:
    # Повертаємо колонки до VARCHAR
    op.alter_column(
        "tasks",
        "priority",
        existing_type=sa.Enum("low", "medium", "high", name="priority"),
        type_=sa.VARCHAR(length=20),
        postgresql_using="priority::varchar",
        existing_nullable=False,
    )

    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.Enum(
            "pending",
            "in_progress",
            "completed",
            name="taskstatus"
        ),
        type_=sa.VARCHAR(length=20),
        postgresql_using="status::varchar",
        existing_nullable=False,
    )

    # Видаляємо Enum типи
    op.execute("DROP TYPE priority")
    op.execute("DROP TYPE taskstatus")
