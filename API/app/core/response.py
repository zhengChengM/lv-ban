"""统一响应体与业务异常。"""
from typing import Any


def ok(data: Any = None, message: str = "ok") -> dict:
    return {"code": 0, "message": message, "data": data}


def paged(items: list, total: int, page: int, page_size: int) -> dict:
    return ok({"list": items, "total": total, "page": page, "pageSize": page_size})


class ApiError(Exception):
    def __init__(self, message: str, code: int = 400, status_code: int = 400) -> None:
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


def unauthorized(message: str = "登录已失效，请重新登录") -> ApiError:
    return ApiError(message, code=401, status_code=401)


def forbidden(message: str = "没有操作权限") -> ApiError:
    return ApiError(message, code=403, status_code=403)


def not_found(message: str = "数据不存在") -> ApiError:
    return ApiError(message, code=404, status_code=404)


def bad_request(message: str) -> ApiError:
    return ApiError(message, code=400, status_code=400)
