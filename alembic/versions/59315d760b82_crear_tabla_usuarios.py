"""crear tabla usuarios

Revision ID: 59315d760b82
Revises: 91d0bc9edda0
Create Date: 2026-04-17 23:18:35.246913

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '59315d760b82'
down_revision: Union[str, Sequence[str], None] = '91d0bc9edda0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'usuarios',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('email', sa.String(), unique=True, index=True, nullable=False),
        sa.Column('nombre', sa.String(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table('usuarios')