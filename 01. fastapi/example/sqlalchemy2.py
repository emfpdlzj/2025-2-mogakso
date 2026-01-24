import asyncio
from sqlalchemy import create_engine


# 비동기방식으로 engine생성
async def async_main():
    async_engine = create_async_engine(
        # DSN: url형식의 문자열. 연결할 데이터베이스를 가리킴.
        #pysqlite드라이버를 이용하여 메모리 모드의 SQLite 데이터베이스에 접속함.
        "sqlite+pysqlite:///:memory:",
        echo=True,
    )

# "postgresql+psycopg2://user:pass@host:port/dbname"
# psycopg2 드라이버를 이용하여 지정한 접속 정보로 PostgreSQL에 접속함 

