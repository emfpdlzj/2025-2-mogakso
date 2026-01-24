import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, mapped_column, Mapped, sessionmaker

AsyncSessionLocal = async_sessionmaker(
  bind=async_engine,
  expire_on_commit=False
)

async with AsyncSessionLocal() as session:
    stmt = select(User).where(User.username == "puddingcamp")
    result = session.execute(stmt)
    user = result.scalars().first()
    print(user)
