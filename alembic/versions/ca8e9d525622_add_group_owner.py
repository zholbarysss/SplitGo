"""add group owner

Revision ID: ca8e9d525622
Revises: eb6fe3f36b7e
Create Date: 2026-11-26 14:56:19.005580

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'ca8e9d525622'
down_revision: Union[str, Sequence[str], None] = 'eb6fe3f36b7e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'groups',
        sa.Column('owner_id', sa.Integer(), nullable=True)
    )

    op.create_index(
        'ix_groups_owner_id',
        'groups',
        ['owner_id'],
        unique=False
    )

    op.create_foreign_key(
        'fk_groups_owner_id',
        'groups',
        'users',
        ['owner_id'],
        ['id']
    )


def downgrade() -> None:
    op.drop_constraint(
        'fk_groups_owner_id',
        'groups',
        type_='foreignkey'
    )

    op.drop_index(
        'ix_groups_owner_id',
        table_name='groups'
    )

    op.drop_column('groups', 'owner_id')