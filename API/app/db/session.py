"""数据库连接与会话。

同一套代码同时支持 SQLite（本地开发）与 MySQL / PostgreSQL（部署），
差异只体现在 DATABASE_URL 与少量连接池参数上，业务代码无需改动。
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


database_url = settings.database_url
_is_sqlite = database_url.startswith("sqlite")
_is_mysql = database_url.startswith("mysql")

engine_options: dict = {"future": True}

if _is_sqlite:
    # SQLite 是单文件、进程内访问，需要放开线程检查
    engine_options["connect_args"] = {"check_same_thread": False}
else:
    # 服务型数据库：每次取连接前探活，避免长连接被服务端回收后报错
    engine_options["pool_pre_ping"] = True

if _is_mysql:
    # MySQL 连接池参数；pool_recycle 需小于服务端 wait_timeout（默认 8 小时）
    engine_options.update(pool_size=10, max_overflow=20, pool_recycle=3600)

engine = create_engine(database_url, **engine_options)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
