import pytest
from appserver.db import create_async_engine, create_session, use_session
from appserver.apps.account import models
from appserver.apps.calendar import models
from sqlmodel import SQLModel
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession
from appserver.app import include_routers
from fastapi.testclient import TestClient
import pytest_asyncio


@pytest_asyncio.fixture(autouse=True)
# db_session()을 pytest fixture로 정의함.
async def db_session():
    # 개별 테스트 준비
    dsn = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(dsn)

    # + :memory:는 커넥션이 바뀌면 DB가 새로 생김
    # 따라서 테스트 동안 같은 커넥션을 유지해야 함.
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        # 테스트 데이터베이스에 테이블이 찌꺼기처럼 남아있을 경우 대비하여 제거
        await conn.run_sync(SQLModel.metadata.create_all)
        # create_all 함수를 실행하면 메타데이터에 등록된 모든 모델의 테이블을 생성함

        # + 세션 팩토리는 보통 engine을 받음 (conn 넣으면 깨질 수 있음)
        session_factory = create_session(engine)

        async with session_factory() as session:
            yield session
            # 개별 테스트 시작
            # 테스트함수에 session을 인자로 주입해준 후 해당 테스트 함수의 동작이 종료되면 다시
            # yield문으로 프로그램 흐름이 돌아와서 yield문 이후 구문을 수행함.

        await conn.run_sync(SQLModel.metadata.drop_all)
        # 개별 테스트 정리
        # begin() 컨텍스트라서 트랜잭션 정리는 자동으로 처리됨 (필요시 rollback을 명시해도 됨)

    await engine.dispose()


@pytest.fixture()
def fastapi_app(db_session: AsyncSession):
    app = FastAPI()  # 애플리케이션 서버 객체를 만듬
    include_routers(app)

    async def override_use_session():  # 라우터 등록.
        # overrides에 주입할 의존성 등록.
        yield db_session

    app.dependency_overrides[use_session] = override_use_session
    # 의존성 오버로, 데이터베이스 세션 객체 주입함.
    return app


# 테스트 클라이언트도 픽스처로 관리
@pytest.fixture()
def client(fastapi_app: FastAPI):
    with TestClient(fastapi_app) as client:
        yield client
