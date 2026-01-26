"""Initialization

Revision ID: 61eec27cfc80
Revises: 
Create Date: 2026-01-16 01:19:50.570993

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


import sqlalchemy_utc #추가
import sqlmodel.sql.sqltypes  #추가
from sqlmodel import Text #추가

# revision identifiers, used by Alembic.
revision: str = '61eec27cfc80'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
