"""请求依赖：当前用户、当前管理员、当前地陪。"""
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.response import forbidden, not_found, unauthorized
from app.core.security import decode_token
from app.db.session import get_db
from app.models import Admin, Guide, User

ROLE_LABELS = {
    "super": "超级管理员",
    "operator": "运营",
    "finance": "财务",
}


def _payload(authorization: str | None) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise unauthorized("请先登录")
    token = authorization[7:].strip()
    try:
        return decode_token(token)
    except Exception as exc:  # noqa: BLE001
        raise unauthorized() from exc


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    payload = _payload(authorization)
    if payload.get("role") == "admin":
        raise unauthorized()
    user = db.get(User, payload.get("sub"))
    if not user:
        raise unauthorized("账号不存在")
    if user.status != "normal":
        raise unauthorized("账号已被禁用")
    return user


def get_current_admin(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Admin:
    payload = _payload(authorization)
    if payload.get("role") != "admin":
        raise unauthorized("请使用运营账号登录")
    admin = db.get(Admin, payload.get("sub"))
    if not admin:
        raise unauthorized("账号不存在")
    return admin


def get_optional_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    """公开接口的可选登录态。"""
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        payload = decode_token(authorization[7:].strip())
    except Exception:  # noqa: BLE001
        return None
    if payload.get("role") == "admin":
        return None
    return db.get(User, payload.get("sub"))


def resolve_guide(db: Session, user: User) -> Guide:
    """地陪侧接口的落地地陪：优先取账号绑定，其次取演示默认地陪。"""
    guide_id = user.guide_id or settings.default_guide_id
    guide = db.get(Guide, guide_id)
    if not guide:
        raise not_found("地陪信息不存在")
    return guide


def require_guide(db: Session, user: User) -> Guide:
    """严格地陪身份：数据库角色为地陪或已绑定地陪的账号。"""
    if user.role != "guide" and not user.guide_id:
        raise forbidden("当前账号不是地陪")
    return resolve_guide(db, user)


def require_role(*roles: str):
    """管理员角色校验：super 始终放行，其余按角色码匹配。"""

    def dependency(admin: Admin = Depends(get_current_admin)) -> Admin:
        role_key = admin.role_key or "operator"
        if role_key != "super" and role_key not in roles:
            raise forbidden("当前账号无权执行该操作")
        return admin

    return dependency
