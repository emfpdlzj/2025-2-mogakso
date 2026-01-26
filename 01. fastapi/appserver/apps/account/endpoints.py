from datetime import timedelta
from os import access
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select, func, update, delete

# func는 SQL함수를 파이썬 코드로 표현하는데 사용
from appserver.db import DbSessionDep
from .models import User
from .exceptions import (
    DuplicatedEmailError,
    DuplicatedusernameError,
    PasswordMismatchError,
    UserNotFoundError,
)
from sqlalchemy.exc import IntegrityError
from .schemas import SignupPayload, UserOut, loginPayload, UserDetailOut, UpdateUserPayload
from .utils import verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from fastapi.responses import JSONResponse
from .deps import CurrentUserDep
from .constants import AUTH_TOKEN_COOKIE_NAME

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


@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserOut)
# 라우팅은 APIRouter 객체의 post() 메서드를 사용하여 라우터에 등록.
async def signup(payload: SignupPayload, session: DbSessionDep) -> User:
    stmt = (
        select(func.count()).select_from(User).where(User.username == payload.username)
    )
    result = await session.execute(stmt)  # 쿼리 실행
    count = result.scalar_one()  # 중복 에러 발생(회원가입/생성 실패)
    if count > 0:
        raise DuplicatedusernameError()

    user = User.model_validate(payload, from_attributes=True)  # 유효성 검사
    session.add(User)  # 세션에 모델 객체 등록
    # 세션에 등록된 객체는 세션이 변경되는 동작의 발생을 추적함.
    # 세션이 추적하는 객체는 대기(pending)상태에 있다고 말함
    try:
        await session.commit()
    except (
        IntegrityError
    ):  # 데이터베이스 질의를 실행시키는 commit()호출에 대해 예외처리로 감쌈.
        raise DuplicatedEmailError()
    # 세션이 관리하는 모든 객체의 변경사항을 db에 반영
    return user


@router.post("/login", status_code=status.HTTP_200_OK)
async def login(payload: LoginPayload, session: DbSessionDep) -> JSONResponse:
    stmt = select(User).where(User.username == payload.username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise UserNotFoundError()

    is_valid = verify_password(payload.password, user.hashed_password)
    if not is_valid:
        raise PasswordMismatchError()

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token=(
        data={
        "sub":user.username,
        "display_name": user.display_name,
        "is_host": user.is_host,
        },
        expires_delta = access_token_expires
    )
    response_data={
        "access_token": access_token,
        "token_type": "bearer",
        "user": user.model_dump(mode="json", exclude={"hashed_password", "email"})
        # JSON으로 안전하게 직렬화 가능한 dict”로 바꾸면서, 특정 필드(비밀번호 해시/이메일)를 응답에서 뺌
    }
    
    now = datetime.now(timezone.utc)
    
    res=JSONResponse(reponse_data, status_code=status.HTTP_200_OK)
    res.set_cookie(
        key=AUTH_TOKEN_COOKIE_NAME,
        value=access_token,
        expires=now+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        httponly=True,
        secure=True,
        samesite="strict" # CSRF 공격 방지 
    )
    return res

@router.get("/@me", response_model = UserDetailOut)
async def me(user:CurrentUserDep)-> User:
    return user

# 계정정보 변경 : 표시명, 이메일, 비밀번호 가능.
@router.patch("/@me", response_model=UserDetailOut())
async def update_user(
    user:CurrentUserDep,
    payload: UpdateUserPayload,
    session:DbSessionDep
)->User:
    updated_data=payload.model_dump(exclude_none=True, exclude={"password", "password_again"})
    # 덤프 메서드로 데이터를 덤프
    
    
    stmt=update(User).where(User.username==user.username).values(**updated_data)
    await session.execute(stmt)
    await session.commit()
    return user

@router.delete("/logout", status_code=status.HTTP_200_OK)
async def logout(user:CurrentUserDep)-> JSONResponse:
    res=JSONResponse({})
    res.delete_cookie(AUTH_TOKEN_COOKIE_NAME)
    return res

@router.delete("/unregister", status_code=status.HTTP_204_NO_CONTENT)
async def unregister(user:CurrentUserDep, session:DbSessionDep)-> None:
    stmt=delete(User).where(User.username==user.username)
    await session.execute(stmt)
    await session.commit()
    return None