from datetime import date, time, datetime, timezone
from typing import TYPE_CHECKING
from pydantic import AwareDatetime
from sqlmodel import SQLModel, Field, Relationship, func, Text, JSON, String, Column
from sqlalchemy_utc import UtcDateTime
from sqlalchemy.dialects.postgresql import JSONB

if TYPE_CHECKING:  # 자료형 검사시 유효한 코드인지 확인에 사용.
    from appserver.apps.account.models import User


class Calendar(SQLModel, table=True):
    __tablename__ = "calendars"
    #  앞뒤에 언더바 두 개(__)가 붙은 이름: 파이썬이 특별하게 취급하는 약속된 이름(매직 속성, dunder)

    id: int = Field(default=None, primary_key=True)
    topics: list[str] = Field(
        sa_type=JSON().with_variant(JSONB(astext_type=Text()), "postgresql"),
        description="게스트와 나눌 주제",
    )
    # list[str]: 문자열을 항목으로 갖는 리스트형 객체. DB에서 JSON 자료형으로 다룸.
    # astext_type=Text(): JSONB열의 값을 텍스트로 변환할 때 사용할 자료형을 Text로 지정.
    description: str = Field(sa_type=Text, description="게스트에게 보여줄 설명")
    google_calendar_id: str = Field(max_length=1024, description="Google Calendar ID")

    host_id: int = Field(foreign_key="users.id", unique=True)
    host: "User" = Relationship(
        back_populates="calendar",
        sa_relationship_kwargs={"uselist": False, "single_parent": True},
        # sa_relationship_kwargs: SQLModel의 Relationship()에서, 내부적으로 생성되는 SQLAlchemy relationship()에 그대로 넘겨줄 옵션들(kwargs)
    )
    # 호스트가 캘린더를 갖는다가 자연스러우니, 캘린더에서 호스트로 관계. -> 캘린더가 호스트에 속한다.
    # 캘린더는 반드시 한 호스트만 가지므로 unique 인자를 줌.
    time_slots: list["TimeSlot"] = Relationship(back_populates="calendar")
    bookings: list["Booking"] = Relationship(back_populates="time_slot")
    created_at: AwareDatetime = Field(
        default=None,
        nullable=False,
        sa_type=UtcDateTime,
        sa_column_kwargs={
            "serv er_default": func.now(),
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


class TimeSlot(SQLModel, table=True):
    __tablename__ = "time_slots"

    id: int = Field(default=None, primary_key=True)
    start_time: time
    end_time: time
    weekdays: list[int] = Field(
        sa_type=JSON().with_variant(JSONB(astext_type=Text()), "postgresql"),
        description="예약 가능한 요일들",
    )

    calendar_id: int = Field(foreign_key="calendars.id")
    calendar: Calendar = Relationship(back_populates="time_slots")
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


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"

    id: int = Field(default=None, primary_key=True)
    when: date
    topics: str
    description: str = Field(sa_type=Text, description="예약 설명")

    time_slot_id: int = Field(foreign_key="time_slots.id")
    time_slot: TimeSlot = Relationship(back_populates="bookings")

    guest_id: int = Field(foreign_key="users.id")
    guest: "User" = Relationship(back_populates="bookings")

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
