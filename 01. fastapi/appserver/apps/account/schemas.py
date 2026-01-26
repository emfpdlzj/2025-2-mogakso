import random, string
from typing import Self
from pydantic import EmailStr, computed_field, model_validator, AwareDatetime
from sqlmodel import SQLModel, Field
from .utils import hash_password


class SignupPayload(SQLModel):
    username: str = Field(
        min_length=4, unique=True, max_length=40, description="사용자 계정 Id"
    )
    # 최소 길이 설정 : min_length
    email: EmailStr = Field(max_length=128, description="사용자 이메일")
    # description : 설명
    display_name: str = Field(
        min_length=4, max_length=40, description="사용자 표시 이름"
    )
    password: str = Field(min_length=8, max_length=128, description="사용자 비밀번호")
    password_again: str = Field(
        min_length=8, max_length=128, description="사용자 비밀번호 확인"
    )

    @model_validator(mode="after")
    def verify_password(self) -> Self:
        if self.password != self.password_again:
            raise ValueError("비밀번호가 일치하지 않습니다.")
        return self

    @model_validator(mode="before")
    @classmethod
    def generate_display_name(cls, data: dict):
        if not data.get("display_name"):
            data["display_name"] = "".join(
                random.choices(string.ascii_letters + string.digits, k=8)
            )
        return data


class UserOut(SQLModel):
    username: str
    display_name = str
    is_host: bool


class loginPayload(SQLModel):
    username: str = Field(min_length=4, unique=True, max_length=40)
    password: str = Field(min_length=8, max_length=128)


class UserDetailOut(UserOut):
    email: EmailStr
    created_at: AwareDatetime
    updated_at: AwareDatetime

class UpdatedUserPayload(SQLModel):
    display_name: str|None = Field(default=None, min_length=4, max_length=40)
    email: EmailStr = Field(max_length=128, description="사용자 이메일")
    password: str = Field(min_length=8, max_length=128, description="사용자 비밀번호")
    password_again: str = Field(
        min_length=8, max_length=128, description="사용자 비밀번호 확인"
    )

    # 최소 하나이상의 필드를 변경해야함. 
    @model_validator(mode="after")
    def check_all_fields_are_none(self)->Self:
        if not self.model_dump(exclude_none=True):
            raise ValueError("최소 하나의 필드는 반드시 제공되어야 합니다.")
        return self

    @model_validator(mode="after")
    def verify_password(self) -> Self:
        if self.password and self.password != self.password_again:
            raise ValueError("비밀번호가 일치하지 않습니다.")
        return self

    @computed_field
    @property
    def hashed_password(self)->str|None:
        if self.password:
            return hash_password(self.password)
        return None