"""旅伴服务端入口。"""
import asyncio
import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.response import ApiError
from app.db.seed import seed
from app.db.session import Base, engine
from app.jobs import auto_cancel_loop

from app.api import admin, auth, client

app = FastAPI(title=settings.project_name, version="1.0.0", docs_url="/docs", redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ApiError)
async def handle_api_error(_: Request, exc: ApiError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(item) for item in first.get("loc", [])[1:]) or "参数"
    return JSONResponse(
        status_code=422,
        content={"code": 422, "message": f"{field}：{first.get('msg', '参数不合法')}", "data": None},
    )


@app.exception_handler(Exception)
async def handle_unexpected(_: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": f"服务端异常：{exc}", "data": None},
    )


app.include_router(auth.router)
app.include_router(client.router)
app.include_router(admin.router)

app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.on_event("startup")
async def bootstrap() -> None:
    Base.metadata.create_all(bind=engine)
    seed()
    # 超时未支付订单自动取消；设置 AUTO_CANCEL_ENABLED=0 可关闭
    if os.getenv("AUTO_CANCEL_ENABLED", "1") != "0":
        app.state.auto_cancel_task = asyncio.create_task(auto_cancel_loop())


@app.on_event("shutdown")
async def shutdown() -> None:
    task = getattr(app.state, "auto_cancel_task", None)
    if task:
        task.cancel()


@app.get("/")
def index():
    return {
        "name": settings.project_name,
        "env": settings.env,
        "docs": "/docs",
        "health": "ok",
    }
