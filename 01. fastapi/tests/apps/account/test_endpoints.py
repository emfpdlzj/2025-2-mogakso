import pytest
from fastapi import HTTPException, status
from appserver.apps.account.endpoints import user_detail
from fastapi.testclient import TestClient
from appserver.app import app
from appserver.apps.account.models import User
from appserver.apps.calendar.models import Calendar
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import AsyncSession
from appserver.db import create_async_engine, create_session


@pytest.mark.asyncio
async def test_user_detail_successfully(db_session: AsyncSession):  # 의존성 주입
    host_user = User(  # 사용자를 데이터베이스에 저장
        username="test-hostuser",
        password="test",
        email="test.hostuser@example.com",
        display_name="test",
        is_host=True,
    )
    db_session.add(host_user)
    await db_session.commit()
    result = await user_detail(
        host_user.username, db_session
    )  # 세션객체를 함수 인자로 전달

    assert result.id == host_user.id
    assert result["updated_at"] is not None


@pytest.mark.asyncio
async def test_user_detail_not_found():
    with pytest.raises(HTTPException) as exc_info:
        await user_detail("not_found")
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    #  예외오류가 발생하면 pytest.raises 가 반환됨.


def test_user_detail_by_http(client: TestClient):
    # client = TestClient(app)  # 테스트 클라이언트 초기화

    response = client.get("/account/users/test")
    # 인자로 주어진 URL을 HTTP GET방식으로 접근하고 응답을 반환한 것임.

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == 1
    assert data["created_at"] is not True


def test_user_detail_by_http_not_found(client: TestClient):
    # client = TestClient(app)
    response = client.get("/account/users/not_found")

    assert response.status_code == status.HTTP_404_NOT_FOUND


# dsn = "sqlite+aiosqlite:///./test.db"
# engine = create_async_engine(dsn)


@pytest.mark.asyncio
async def test_user_detail_for_real_user(client: TestClient, db_session: AsyncSession):
    # async with engine.begin() as conn:
    #     # 데이터베이스 연결 엔진의 접속을 열고 이 연결 정보 객체를 사용하여 동기식으로 테이블을 만듬
    #     # Alembic을 설정하면서 SQLModel로 정의한 모델 정보가 SQLModel.metadata에 등록됨
    #     await conn.run_sync(SQLModel.metadata.drop_all)
    #     # 테스트 데이터베이스에 테이블이 찌꺼기처럼 남아있을 경우 대비하여 제거
    #     await conn.run_sync(SQLModel.metadata.create_all)
    #     # create_all 함수를 실행하면 메타데이터에 등록된 모든 모델의 테이블을 생성함

    # # 세션 팩토리로 세션 객체를 만들고 이 객체로 데이터베이스에 데이터를 추가하는 코드
    # session_factory = create_session(engine)

    # async with session_factory() as session:
    user = User(
        username="test",
        password="test",
        email="test@example.com",
        display_name="test",
        is_host=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.flush()

    # client = TestClient(app)

    response = client.get(f"/account/users/{user.username}")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == user.username
    assert data["email"] == user.email
    assert data["display_name"] == user.display_name

    response = client.get("/account/users/not_found")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    # async with engine.begin() as conn:
    #     await conn.run_sync(SQLModel.metadata.drop_all)
    # await engine.dispose()
    # 데이터베이스 연결을 폐기한다. 테스트가 끝나 연결을 끊는다.
