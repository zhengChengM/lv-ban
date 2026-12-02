"""登录鉴权：C 端手机号验证码、B 端运营账号。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.api.serialize import guide_out, user_out
from app.core.config import settings
from app.core.response import bad_request, ok
from app.core.security import create_token
from app.db.session import get_db
from app.models import Admin, Guide, User
from app.ratelimit import check
from app.schemas import LoginIn, ProfileIn, SmsCodeIn
from app.utils import now_text

router = APIRouter(tags=["鉴权"])


def _verify_code(code: str) -> None:
    if code != settings.demo_sms_code:
        raise bad_request("验证码错误，请重新输入")


def _profile_of(user: User, guide: Guide | None) -> dict:
    if guide:
        return {
            "roleName": "地陪",
            "name": guide.name,
            "avatar": guide.avatar,
            "phone": guide.phone,
            "badge": "认证地陪",
            "bio": guide.slogan,
        }
    return {
        "roleName": "游客",
        "name": user.name,
        "avatar": user.avatar,
        "phone": user.phone,
        "badge": user.badge or "旅行者",
        "bio": user.bio or "喜欢在陌生城市散步的人",
    }


@router.post("/api/auth/sms-code")
def send_sms_code(payload: SmsCodeIn):
    check(f"sms:{payload.phone}", limit=5, window=60)
    return ok({"phone": payload.phone, "code": settings.demo_sms_code}, "验证码已发送")


@router.post("/api/auth/login")
def login(payload: LoginIn, db: Session = Depends(get_db)):
    check(f"login:{payload.phone}", limit=10, window=60)
    _verify_code(payload.code)
    user = db.query(User).filter(User.phone == payload.phone).first()
    if not user:
        user = User(
            id=f"u_{now_text().replace('-', '').replace(':', '').replace(' ', '')}",
            phone=payload.phone,
            name=f"旅行者{payload.phone[-4:]}",
            avatar="/static/art/avatar-tourist.svg",
            gender="保密",
            role="tourist",
            city="成都",
            level="新用户",
            status="normal",
            badge="旅行者",
            bio="喜欢在陌生城市散步的人",
            registered_at=now_text(),
            last_active=now_text(),
        )
        db.add(user)
    user.last_active = now_text()
    db.commit()
    db.refresh(user)

    guide = db.get(Guide, user.guide_id) if user.guide_id else None
    return ok(
        {
            "token": create_token(user.id, "user"),
            "user": user_out(user),
            "profile": _profile_of(user, guide),
            "guideId": guide.id if guide else None,
        }
    )


@router.post("/api/auth/logout")
def logout():
    return ok(True)


@router.get("/api/auth/me")
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    guide = db.get(Guide, user.guide_id) if user.guide_id else None
    return ok({"user": user_out(user), "profile": _profile_of(user, guide), "guideId": guide.id if guide else None})


@router.put("/api/auth/profile")
def update_profile(
    payload: ProfileIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.nickname:
        user.name = payload.nickname
    if payload.gender:
        user.gender = payload.gender
    if payload.avatar:
        user.avatar = payload.avatar
    if payload.bio:
        user.bio = payload.bio
    if payload.city:
        user.city = payload.city
    db.commit()
    db.refresh(user)
    return ok(user_out(user))


@router.post("/api/admin/auth/login")
def admin_login(payload: LoginIn, db: Session = Depends(get_db)):
    check(f"admin-login:{payload.phone}", limit=10, window=60)
    _verify_code(payload.code)
    admin = db.query(Admin).filter(Admin.phone == payload.phone).first()
    if not admin:
        raise bad_request("该手机号未开通运营权限")
    if admin.status != "normal":
        raise bad_request("账号已被禁用")
    return ok(
        {
            "token": create_token(admin.id, "admin"),
            "admin": {
                "id": admin.id,
                "name": admin.name,
                "role": admin.role,
                "avatar": admin.avatar,
                "phone": admin.phone,
            },
        }
    )


@router.get("/api/admin/auth/me")
def admin_me(admin: Admin = Depends(get_current_admin)):
    return ok(
        {
            "id": admin.id,
            "name": admin.name,
            "role": admin.role,
            "avatar": admin.avatar,
            "phone": admin.phone,
        }
    )
