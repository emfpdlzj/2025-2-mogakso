from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship, func, Column, AutoString
from pydantic import EmailStr, AwareDatetime, model_validator

# AwareDatetime: 시간대 처리하기
from sqlalchemy import UniqueConstraint
from sqlalchemy_utc import UtcDateTime
from typing import TYPE_CHECKING

import random, string

if TYPE_CHECKING:
    from appserver.apps.calendar.models import Calendar, Booking


class User(SQLModel, table=True):
    __tablename__ = (
        "users"  # 데이터베이스 테이블의 이름 지정. SQLModel 클래스를 상속함.
    )
    __table_args__ = (
        UniqueConstraint("email", name="uq_email"),
        # 고윳값 제약을 설정한다.
        # __table_args__는 모델에 매핑되는 테이블에 적용할 설정을 정의하는 데 사용된다.
    )

    id: int = Field(default=None, primary_key=True)
    # 기본키 id. None으로 기본값을 설정해줘야 됨.
    username: str = Field(
        min_length=4, unique=True, max_length=40, description="사용자 계정 Id"
    )
    # 최소 길이 설정 : min_length
    email: EmailStr = Field(max_length=128, description="사용자 이메일")
    # description : 설명
    display_name: str = Field(
        min_length=4, max_length=40, description="사용자 표시 이름"
    )
    hashed_password: str = Field(
        min_length=8, max_length=128, description="사용자 비밀번호"
    )
    is_host: bool = Field(default=False, description="사용자 호스트 여부")

    oauth_accounts: list["OAuthAccount"] = Relationship(back_populates="user")
    # OAuthAccount 각주처리: 해당 자료형(클래스) 지연 평가

    calendar: "Calendar" = Relationship(
        back_populates="host",
        sa_relationship_kwargs={"uselist": False, "single_parent": True},
        # uselist: 관계의 다중성 여부. True: 1:N
        # single_parent: 부모가 하나, 자식 객체는 반드시 한 부모 객체에만 연결됨.
        # 부모 객첵 삭제되면 자식 객체도 삭제됨.
        # 자식 객체를 다른 부모객체로 재할당할 수 없음.
    )

    bookings: list["Booking"] = Relationship(back_populates="guest")
    created_at: AwareDatetime = Field(
        default=None,
        nullable=False,
        sa_type=UtcDateTime,
        # sa_type: SQLAlchemy type(컬럼 타입)
        # 어떤 필드(컬럼)가 DB에 저장될 때 DB 타입을 지정하는 용도
        sa_column_kwargs={
            # sa_column_kwargs는 SQLAlchemy Column 클래스에 사용할 인자 설정
            # SQLModel이 자료형 각주를 기반으로 Column을 자동으로 만들어줌.
            "server_default": func.now(),
            # server_default: 데이터베이스 영역에서 처리
            # 특정 열에 값이 주어지지 않은 경우 데이터베이스에서 지정한 기본값을 넣도록 테이블을 생성할 때 설정함.
            # func는 SQLAlchemy에서 제공하는 객체로, DB에서 제공하는 함수나 SQL 함수를 사용하도록
            # SQL 질의문을 작성하는 유틸리티.
        },
    )

    updated_at: AwareDatetime = Field(
        default=None,
        nullable=False,
        sa_type=UtcDateTime,
        sa_column_kwargs={
            "server_default": func.now(),
            "onupdate": lambda: datetime.now(timezone.utc),
            # onupdate: ORM의 객체 데이터가 갱신될 때 호출될 파이썬 객체를 받는다.
            # ORM 객체 데이터 갱신은 DB가 아닌 ORM 층에서 처리함.
            # 그래서 ORM에서 데이터가 갱신할 때 지정한 호출 가능한 객체인 함수나 메서드를 인자 자체로 받음.
        },
    )

    # #pyndatic에서 모델 수준의 유효성 검사와 데이터 변환
    # @model_validator(mode="befor")
    # @classmethod
    # def generate_display_name(cls, data: dict):
    #     if not data.get("display_name"):
    #         data["display_name"] = "".join(
    #             random.choices(string.ascii_letters + string.digits, k=8)
    #         )
    #     return data


# OAuthAccount : 소셜 로그인을 하면 해당 소셜 로그인 제공자 정보를 저장함.
class OAuthAccount(SQLModel, table=True):
    __tablename__ = "oauth_accounts"
    __table_args__ = (
        UniqueConstraint(
            "provider", "provider_account_id", name="uq_provider_provider_account_id"
        ),
    )

    id: int = Field(default=None, primary_key=True)
    provider: str = Field(max_length=10, description="OAuth 제공자")
    provider_account_id: str = Field(max_length=128, description="OAuth 제공자 계정 ID")

    user_id: int = Field(foreign_key="users.id")
    # 외래키
    user: User = Relationship(back_populates="oauth_accounts")
    # Relationship(): 모델 간 관계 정보를 담은 RelationshipInfo 객체를 반환

    created_at: AwareDatetime = Field(
        default=None,
        nullable=False,
        sa_type=UtcDateTime,
        sa_column_kwargs={
            "server_default": func.now(),
        },
    )

    updated_at: AwareDatetime = Field(
        default=None,
        nullable=False,
        sa_type=UtcDateTime,
        sa_column_kwargs={
            "server_default": func.now(),
            "onupdate": lambda: datetime.now(timezone.utc),
        },
    )
