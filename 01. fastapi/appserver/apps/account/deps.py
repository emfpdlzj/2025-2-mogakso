from calendar import AUGUST
from typing import Annotated
from datetime import datetime, timezone, timedelta
from sqlmodel import select
from fastapi import Depends, Cookie, HTTPException, status

# cookie: 클라이언트에 저장된 쿠키를 가져옴
from appserver.db import DbSessionDep
from .exceptions import InvalidTokenError, ExpiredTokenError, UserNotFoundError
from .models import User
from .utils import decode_token, ACCESS_TOKEN_EXPIRE_MINUTES
from .constants import AUTH_TOKEN_COOKIE_NAME


async def get_current_user(
    auth_token: Annotated[str, Cookie(...)],
    db_session: DbSessionDep,
):
    return


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def get_current_user(
    auth_token: Annotated[str | None, Cookie(...)],
    db_session: DbSessionDep,
):
    if auth_token is None:  # 쿠키에 auth 토큰이 있는지 검사
        raise InvalidTokenError()

    try:
        decoded = decode_token(auth_token)
    except Exception as e:
        raise InvalidTokenError() from e
        # auth token값이 유효한지 검증함

    expires_at = datetime.fromtimestamp(decoded["exp"], tz=timezone.utc)
    now = datetime.now(timezone.utc)
    if now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) < expires_at:
        raise ExpiredTokenError()

    stmt = select(User).where(User.username == decoded["sub"])
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise UserNotFoundError()
    return user



CurrentUserDep = Annotated[User, Depends(get_current_user)]
