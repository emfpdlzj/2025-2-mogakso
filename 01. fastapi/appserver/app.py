from fastapi import FastAPI

from apps import account
from .apps.account.endpoints import router as account_router

app = FastAPI()


def include_routers(_app: FastAPI):
    _app.include_router(account_router)


# FastAPI 애플리케이션 서버 객체인 app으로 바로 라우터를 등록하지 않고 라추터 등록 함수로 분리해서 수행함.

include_routers(app)
