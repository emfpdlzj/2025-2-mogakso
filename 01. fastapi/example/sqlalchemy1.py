from sqlalchemy import create_engine
#SQLite 메모리 DB 예제
engine=create_engine(
  "sqlite+pysqlite:///:memory:",
  echo=True,
  future=True,
)