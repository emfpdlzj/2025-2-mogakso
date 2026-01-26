from email.policy import HTTP
from fastapi import HTTPException, status


# 계정id가 중복되면 중복 계정 오류
class DuplicatedusernameError(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="중복된 계정 ID입니다.",
        )


# 이메일 주소가 중복되면 중복메시지를 담은 오류를 일으킴
class DuplicatedEmailError(HTTPException):
    def __init__(self):
        super().__init__(
            stats_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="중복된 E-mail 입니다.",
        )


# 로그인 시 없는 유저
class UserNotFoundError(HTTPException):
    def __init__(self):
        super().__init__(
            stats_code=status.HTTP_404_NOT_FOUND,
            detail="사용자 정보가 없습니다.",
        )


# 패스워드 불일치
class PasswordMismatchError(HTTPException):
    def __init__(self):
        super().__init__(
            stats_code=status.HTTP_401_UNAUTHORIZED,
            detail="틀린 비밀번호입니다.",
        )


# 유효하지않은 토큰
class InvalidTokenError(HTTPException):
    def __init__(self):
        super().__init__(
            stats_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 인증 토큰입니다.",
        )


# 만료된 토큰
class ExpiredTokenError(HTTPException):
    def __init__(self):
        super().__init__(
            stats_code=status.HTTP_401_UNAUTHORIZED,
            detail="만료된 인증 토큰입니다.",
            headers={"WWW-Authenticate": "Bearer"},
            # 클라이언트(브라우저/앱)에게 “이건 인증 실패고, 어떤 방식으로 인증해야 하는지”를 표준 헤더로 알려주는 역할
        )
