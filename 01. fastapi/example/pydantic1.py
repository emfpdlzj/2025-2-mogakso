from pydantic import BaseModel, EmailStr


class User(BaseModel):
    username: str
    email: EmailStr
    is_host: bool


# 올바른 데이터
user = User(
    username="QwerA",
    email="redryan@ajou.ac.kr",
    is_host=True,
)

print(user)

# 잘못된 데이터 테스트
try:
    user = User(username="asdf", email="asdf-1234", is_host="yes,")
except Exception as e:
    print(e)
