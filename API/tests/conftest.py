"""pytest 公共夹具：使用独立的临时 SQLite 库，避免污染开发库。"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# 必须在导入 app 之前指定测试库
os.environ["DATABASE_URL"] = f"sqlite:///{(BASE_DIR / 'data' / '_test.db').as_posix()}"
os.environ["AUTO_CANCEL_ENABLED"] = "0"

import pytest  # noqa: E402

from app.db.session import Base, SessionLocal, engine  # noqa: E402


@pytest.fixture()
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
