import asyncio
from sqlalchemy.engine import Connection

from logging.config import fileConfig
from sqlalchemy import pool
from alembic import context

from sqlalchemy.ext.asyncio import (
    create_async_engine,
)  # ! AsyncEngine 직접 생성 대신 이걸 사용

from appserver.apps.account import models  # noqa 마이그레이션 할 모델정보
from appserver.apps.calendar import models  # noqa 마이그레이션 할 모델정보
from sqlmodel import SQLModel
from appserver.db import DSN  # db파일 안 DSN객체 import


# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
if config.config_file_name is not None:  # ! None 방어 (환경에 따라 None일 수 있음)
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = SQLModel.metadata  # 변경
# SQLModel이 관리하는  metadata에 정의한 모델 등록

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def do_run_migrations(connection: Connection) -> None:
    # 마이그레이션을 수행하는 함수
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    # 비동기환경에서 do_run_migrations 실행
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    configuration = config.get_section(config.config_ini_section, {})

    configuration["sqlalchemy.url"] = DSN  # DSN 설정

    connectable = (
        create_async_engine(  # ! AsyncEngine(...) 대신 create_async_engine 사용
            configuration["sqlalchemy.url"],
            poolclass=pool.NullPool,
        )
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
        # 비동기 맥락에서 do_run_migrations 실행

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())  # 비동기 함수를 비동기로 동작
