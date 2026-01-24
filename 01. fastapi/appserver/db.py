from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
    AsyncEngine,
)
from typing import Annotated
from fastapi import Depends


def create_engine(dsn: str):
    return create_async_engine(
        dsn,
        echo=True,
    )


def create_session(async_engine: AsyncEngine | None = None):
    if async_engine is None:
        async_engine = create_engine()
        return async_sessionmaker(
            async_engine,
            expire_on_commit=False,
            autoflush=False,
            class_=AsyncSession,
        )


async def use_session():
    async with async_session_factory() as session:
        yield session


DSN = "sqlite+aiosqlite:///.local.db"
# DB DSN을 빼서 별도로 정의 -> db.py파일이 있는 경로에 local.db라는 이름으로 SQLLite3 데이터베이스 파일이 생성되게 함.
engine = create_engine(DSN)

async_session_factory = create_session(engine)

DbSessionDep = Annotated[AsyncSession, Depends(use_session)]
