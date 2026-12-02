"""配置加载：优先读取 .env.<ENV>，其次 .env。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
ENV = os.getenv("LVBAN_ENV", "development")


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(BASE_DIR / f".env.{ENV}")
_load_env_file(BASE_DIR / ".env")


class Settings:
    env: str = ENV
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))

    data_dir: Path = BASE_DIR / os.getenv("DATA_DIR", "data")
    upload_dir: Path = BASE_DIR / os.getenv("UPLOAD_DIR", "uploads")
    static_dir: Path = BASE_DIR / "static"

    database_url: str = os.getenv("DATABASE_URL") or f"sqlite:///{(data_dir / 'lvban.db').as_posix()}"

    jwt_secret: str = os.getenv("JWT_SECRET", "lvban-dev-secret")
    jwt_algorithm: str = "HS256"
    jwt_expire_days: int = int(os.getenv("JWT_EXPIRE_DAYS", "7"))

    commission_rate: float = float(os.getenv("COMMISSION_RATE", "15"))
    demo_sms_code: str = os.getenv("DEMO_SMS_CODE", "123456")
    default_guide_id: str = os.getenv("DEFAULT_GUIDE_ID", "g_lin")

    project_name: str = "旅伴服务端"
    api_prefix: str = "/api"


settings = Settings()

settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)
