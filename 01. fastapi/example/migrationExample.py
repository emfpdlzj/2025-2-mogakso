"""Initialization

Revision ID: 97f84c382489
Revises:
Create Date: 2026-01-16 00:53:43.421298

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
# 실행마다 내용 달라짐
revision: str = "97f84c382489"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

from sqlalchemy import Column, Integer, String, Table, Metadata
users = Table(
  'users',
  metadata,
  Column('id', Integer, primary_key=True),
  Column('username',String(length=40), nullable=False),
  Colum('email', String(length=128),nullable=False, unique=True),
  # 생략 
)

def upgrade() -> None:
    # DB스키마 변경(생성, 변경, 삭제) 로직 작성
    users.create(bind=op.get_bind()) # op객체로 DB 조작 가능
    """Upgrade schema."""



def downgrade() -> None:
    # upgrade에서 적용한 변경을 되돌리는 로직
    """Downgrade schema."""
    users.drop(bind=op.get_bind())
