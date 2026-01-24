from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from appserver.db import DbSessionDep
from .models import User

router = APIRouter(prefix="/account")


@router.get("/users/{username}")
async def user_detail(username: str, session: DbSessionDep) -> User:
    # HTTP요청이 일어나 user_detail()이 호출될 때 DbSessionDep의 각주된 use_session을 호출해서
    # 받은 데이터베이스 세션 객체를 FastAPI가 session인자로 주입해줌.

    # dsn = "sqlite+aiosqlite:///./test.db"
    # # sqlite: SQLite3에 연결할 데이터베이스리는 의미
    # # aiosqlite: 연결할 데이터베이스에 사용할 드라이버
    # #./test.db: SQLite 3 의 데이터베이스를 test.db라는 이름을 갖는 파일로 다룬다는 의미
    # engine = create_async_engine(dsn)
    # async with engine.connect() as conn:
    #     await conn.run_sync(SQLModel.metadata.drop_all)
    #     await conn.run_sync(SQLModel.metadata.create_all)
    #     await conn.commit()

    # session_factory = create_session(engine)

    # async with session_factory() as session:
    #     stmt = select(User).where(User.username == username)
    #     #SQL 질의문
    #     result = await session.execute(stmt)
    #     user = result.scalar_one_or_none()

    #     if user:
    #         return user
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is not None:
        return user

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
