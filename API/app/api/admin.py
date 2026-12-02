"""B 端接口：运营中台的全部管理能力。"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import ROLE_LABELS, get_current_admin, require_role
from app.api.serialize import (
    application_out,
    audit_log_out,
    city_out,
    goods_out,
    guide_out,
    notification_out,
    order_out,
    post_out,
    settings_out,
    transaction_out,
    user_out,
    withdrawal_out,
)
from app.core.response import bad_request, not_found, ok
from app.db.session import get_db
from app.models import (
    Admin,
    AuditLog,
    City,
    CouponTemplate,
    Feedback,
    Goods,
    GoodsReview,
    Guide,
    GuideApplication,
    Notification,
    Order,
    Post,
    Refund,
    Setting,
    Transaction,
    User,
    UserCoupon,
    Wallet,
    Withdrawal,
)
from app.schemas import AccountIn, CityIn, CouponIn, ReasonIn, ReplyIn, RoleIn, SettingsIn, StatusIn
from app.services import (
    add_timeline,
    gen_id,
    log_action,
    push_notification,
    release_coupon,
)
from app.utils import money, now_text

router = APIRouter(tags=["B 端"])

PAID_STATUS = (1, 2, 3, 4)
OPERATOR_FALLBACK = "周予安"


def _operator(admin: Admin) -> str:
    return admin.name or OPERATOR_FALLBACK


def _page(rows: list, page: int, page_size: int) -> list:
    return rows[(page - 1) * page_size : page * page_size]


def _list_payload(items: list, total: int, page: int, page_size: int, counts: dict | None = None) -> dict:
    data = {"list": items, "total": total, "page": page, "pageSize": page_size}
    if counts is not None:
        data["counts"] = counts
    return ok(data)


# ---------------- 数据看板 ----------------

def _anchor(db: Session) -> datetime:
    latest = db.query(func.max(Order.created_at)).scalar()
    if latest:
        return datetime.strptime(latest[:10], "%Y-%m-%d")
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def _all_orders(db: Session) -> list[Order]:
    return db.query(Order).all()


def _in_range(orders: list[Order], days: int, offset: int = 0) -> list[Order]:
    anchor = None
    if orders:
        anchor = max(item.created_at for item in orders)
        anchor = datetime.strptime(anchor[:10], "%Y-%m-%d")
    else:
        anchor = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    end = anchor + timedelta(days=1) - timedelta(days=offset * days)
    start = end - timedelta(days=days)
    start_text = start.strftime("%Y-%m-%d 00:00")
    end_text = end.strftime("%Y-%m-%d 00:00")
    return [item for item in orders if start_text <= item.created_at < end_text]


@router.get("/api/admin/dashboard/kpis")
def dashboard_kpis(days: int = 30, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    orders = _all_orders(db)
    current = _in_range(orders, days)
    previous = _in_range(orders, days, 1)
    paid = [item for item in current if item.status in PAID_STATUS]
    paid_prev = [item for item in previous if item.status in PAID_STATUS]
    gmv = money(sum(item.amount for item in paid))
    gmv_prev = money(sum(item.amount for item in paid_prev))
    rated = [item for item in current if item.rating]
    rated_prev = [item for item in previous if item.rating]
    positive = (len([i for i in rated if i.rating >= 4]) / len(rated) * 100) if rated else 0
    positive_prev = (len([i for i in rated_prev if i.rating >= 4]) / len(rated_prev) * 100) if rated_prev else 0

    anchor = _anchor(db)
    start_text = (anchor - timedelta(days=days - 1)).strftime("%Y-%m-%d 00:00")
    new_users = (
        db.query(User)
        .filter(User.registered_at >= start_text, User.registered_at < (anchor + timedelta(days=1)).strftime("%Y-%m-%d 00:00"))
        .count()
    )
    prev_start = (anchor - timedelta(days=days * 2 - 1)).strftime("%Y-%m-%d 00:00")
    prev_users = (
        db.query(User)
        .filter(User.registered_at >= prev_start, User.registered_at < start_text)
        .count()
    )

    avg = gmv / len(paid) if paid else 0
    avg_prev = gmv_prev / len(paid_prev) if paid_prev else 0
    return ok(
        {
            "gmv": gmv,
            "gmvDelta": ((gmv - gmv_prev) / gmv_prev * 100) if gmv_prev else 0,
            "orderCount": len(current),
            "orderDelta": ((len(current) - len(previous)) / len(previous) * 100) if previous else 0,
            "avgAmount": money(avg),
            "avgDelta": ((avg - avg_prev) / avg_prev * 100) if avg_prev else 0,
            "newUsers": new_users,
            "usersDelta": ((new_users - prev_users) / prev_users * 100) if prev_users else 0,
            "positiveRate": round(positive, 1),
            "positiveDelta": round(positive - positive_prev, 1),
        }
    )


@router.get("/api/admin/dashboard/daily")
def dashboard_daily(days: int = 30, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    orders = _all_orders(db)
    anchor = _anchor(db)
    labels, gmv, order_counts, user_counts, prev_gmv = [], [], [], [], []

    for index in range(days - 1, -1, -1):
        day = anchor - timedelta(days=index)
        key = day.strftime("%Y-%m-%d")
        labels.append(key[5:])
        day_orders = [item for item in orders if item.created_at[:10] == key]
        gmv.append(money(sum(item.amount for item in day_orders if item.status in PAID_STATUS)))
        order_counts.append(len(day_orders))
        user_counts.append(db.query(User).filter(User.registered_at.like(f"{key}%")).count())

    for index in range(days - 1, -1, -1):
        day = anchor - timedelta(days=index + days)
        key = day.strftime("%Y-%m-%d")
        day_orders = [item for item in orders if item.created_at[:10] == key]
        prev_gmv.append(money(sum(item.amount for item in day_orders if item.status in PAID_STATUS)))

    return ok({"labels": labels, "gmv": gmv, "orders": order_counts, "users": user_counts, "prevGmv": prev_gmv})


@router.get("/api/admin/dashboard/status-distribution")
def status_distribution(days: int = 30, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    orders = _in_range(_all_orders(db), days)
    return ok([{"status": status, "value": len([i for i in orders if i.status == status])} for status in range(6)])


@router.get("/api/admin/dashboard/city-ranking")
def city_ranking(
    days: int = 30,
    limit: int = 6,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    orders = [item for item in _in_range(_all_orders(db), days) if item.status in PAID_STATUS]
    summary: dict[str, dict] = {}
    for item in orders:
        bucket = summary.setdefault(item.city, {"city": item.city, "amount": 0.0, "count": 0})
        bucket["amount"] = money(bucket["amount"] + item.amount)
        bucket["count"] += 1
    rows = sorted(summary.values(), key=lambda row: row["amount"], reverse=True)[:limit]
    return ok(rows)


@router.get("/api/admin/dashboard/guide-ranking")
def guide_ranking(
    days: int = 30,
    limit: int = 5,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    orders = [item for item in _in_range(_all_orders(db), days) if item.status in PAID_STATUS]
    guides = {item.id: item for item in db.query(Guide).all()}
    summary: dict[str, dict] = {}
    for item in orders:
        bucket = summary.setdefault(
            item.guide_id,
            {
                "id": item.guide_id,
                "name": item.guide_name,
                "avatar": item.guide_avatar,
                "city": item.city,
                "amount": 0.0,
                "count": 0,
                "rating": guides[item.guide_id].rating if item.guide_id in guides else 0,
            },
        )
        bucket["amount"] = money(bucket["amount"] + item.amount)
        bucket["count"] += 1
    rows = sorted(summary.values(), key=lambda row: row["amount"], reverse=True)[:limit]
    return ok(rows)


@router.get("/api/admin/dashboard/todos")
def dashboard_todos(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return ok(
        [
            {
                "key": "audit",
                "label": "地陪入驻待审",
                "count": db.query(GuideApplication).filter(GuideApplication.status == "pending").count(),
                "desc": "实名与资质材料",
                "to": "/guides/audit",
                "tone": "coral",
            },
            {
                "key": "goods",
                "label": "商品待审核",
                "count": db.query(Goods).filter(Goods.status == "pending").count(),
                "desc": "新发布服务",
                "to": "/goods",
                "tone": "blue",
            },
            {
                "key": "posts",
                "label": "社区内容待审",
                "count": db.query(Post).filter(Post.status == "pending").count(),
                "desc": "含举报内容",
                "to": "/community",
                "tone": "amber",
            },
            {
                "key": "withdraw",
                "label": "提现待处理",
                "count": db.query(Withdrawal).filter(Withdrawal.status == "pending").count(),
                "desc": "等待财务打款",
                "to": "/finance/withdrawals",
                "tone": "green",
            },
            {
                "key": "feedback",
                "label": "客服待回复",
                "count": db.query(Feedback).filter(Feedback.status == "pending").count(),
                "desc": "用户意见反馈",
                "to": "/feedback",
                "tone": "blue",
            },
        ]
    )


# ---------------- 订单 ----------------

@router.get("/api/admin/orders")
def admin_orders(
    status: str = "all",
    keyword: str = "",
    city: str = "all",
    date_from: str = Query(default="", alias="from"),
    date_to: str = Query(default="", alias="to"),
    page: int = 1,
    pageSize: int = 10,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Order).order_by(Order.created_at.desc()).all()
    counts = {str(item): len([row for row in rows if row.status == item]) for item in range(6)}

    text = keyword.strip().lower()
    filtered = []
    for item in rows:
        if status != "all" and str(item.status) != str(status):
            continue
        if city != "all" and item.city != city:
            continue
        if date_from and item.created_at[:10] < date_from:
            continue
        if date_to and item.created_at[:10] > date_to:
            continue
        if text and text not in f"{item.id}{item.tourist_name}{item.guide_name}".lower():
            continue
        filtered.append(item)

    return _list_payload(
        [order_out(db, item) for item in _page(filtered, page, pageSize)],
        len(filtered),
        page,
        pageSize,
        counts,
    )


@router.post("/api/admin/orders/{order_id}/cancel")
def admin_cancel_order(
    order_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise not_found("订单不存在")
    if order.status not in (0, 1):
        raise bad_request("当前订单不可取消")
    order.status = 5
    release_coupon(db, order)
    add_timeline(db, order.id, "订单取消", f"平台 · {_operator(admin)}")
    log_action(db, "取消订单", order.id, "运营侧关闭订单", _operator(admin))
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/admin/orders/{order_id}/finish")
def admin_finish_order(
    order_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise not_found("订单不存在")
    if order.status != 2:
        raise bad_request("只有服务中的订单可以结束")
    order.status = 3
    add_timeline(db, order.id, "服务结束", f"平台 · {_operator(admin)}")
    log_action(db, "结束服务", order.id, "", _operator(admin))
    db.commit()
    return ok(order_out(db, order))


# ---------------- 地陪与入驻 ----------------

@router.get("/api/admin/guides")
def admin_guides(
    keyword: str = "",
    city: str = "all",
    status: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Guide).order_by(Guide.rating.desc()).all()
    text = keyword.strip().lower()
    data = [
        guide_out(item)
        for item in rows
        if (city == "all" or item.city == city)
        and (status == "all" or item.status == status)
        and (not text or text in f"{item.name}{item.phone}{item.city}".lower())
    ]
    return ok(data)


@router.post("/api/admin/guides/{guide_id}/toggle-status")
def toggle_guide_status(
    guide_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    guide = db.get(Guide, guide_id)
    if not guide:
        raise not_found("地陪不存在")
    guide.status = "paused" if guide.status == "active" else "active"
    log_action(db, "恢复地陪服务" if guide.status == "active" else "暂停地陪服务", guide.name, "", _operator(admin))
    db.commit()
    return ok(guide_out(guide))


@router.get("/api/admin/applications")
def admin_applications(
    status: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(GuideApplication).order_by(GuideApplication.submitted_at.desc()).all()
    counts = {
        key: len([item for item in rows if item.status == key])
        for key in ("pending", "approved", "rejected")
    }
    data = [application_out(item) for item in rows if status == "all" or item.status == status]
    return ok({"list": data, "total": len(data), "counts": counts})


@router.post("/api/admin/applications/{application_id}/approve")
def approve_application(
    application_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    application = db.get(GuideApplication, application_id)
    if not application:
        raise not_found("申请不存在")
    if application.status != "pending":
        raise bad_request("该申请已处理")
    application.status = "approved"
    application.reviewer = _operator(admin)
    application.reviewed_at = now_text()
    application.reason = ""

    existing = db.query(Guide).filter(Guide.phone == application.phone).first()
    if not existing:
        guide = Guide(
            id=gen_id("g_"),
            user_id=application.user_id,
            name=application.name,
            avatar=application.avatar,
            city=application.city,
            phone=application.phone,
            rating=5,
            reviews=0,
            years=application.years,
            orders=0,
            income=0,
            status="active",
            verified=True,
            tags=application.tags,
            slogan=application.intro[:24],
            joined_at=now_text()[:10],
            service_count=0,
        )
        db.add(guide)
        db.flush()
        if application.user_id:
            user = db.get(User, application.user_id)
            if user:
                user.role = "guide"
                user.guide_id = guide.id
                user.badge = "认证地陪"

    log_action(db, "通过入驻申请", application.name, f"城市：{application.city}", _operator(admin))
    if application.user_id:
        push_notification(
            db,
            "user",
            "audit",
            "入驻申请已通过",
            f"你已成为{application.city}认证地陪，可以发布服务了",
            "/pages/mine/index",
            application.user_id,
        )
    db.commit()
    return ok(application_out(application))


@router.post("/api/admin/applications/{application_id}/reject")
def reject_application(
    application_id: str,
    payload: ReasonIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    application = db.get(GuideApplication, application_id)
    if not application:
        raise not_found("申请不存在")
    if application.status != "pending":
        raise bad_request("该申请已处理")
    if not payload.reason.strip():
        raise bad_request("请填写驳回原因")
    application.status = "rejected"
    application.reason = payload.reason
    application.reviewer = _operator(admin)
    application.reviewed_at = now_text()
    log_action(db, "驳回入驻申请", application.name, payload.reason, _operator(admin))
    if application.user_id:
        push_notification(
            db,
            "user",
            "audit",
            "入驻申请未通过",
            payload.reason,
            "/pages/mine/apply",
            application.user_id,
        )
    db.commit()
    return ok(application_out(application))


# ---------------- 服务商品 ----------------

@router.get("/api/admin/goods")
def admin_goods(
    status: str = "all",
    keyword: str = "",
    city: str = "all",
    goods_type: str = Query(default="all", alias="type"),
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Goods).order_by(Goods.created_at.desc()).all()
    counts = {
        key: len([item for item in rows if item.status == key])
        for key in ("online", "pending", "offline", "forced")
    }
    text = keyword.strip().lower()
    data = [
        goods_out(item)
        for item in rows
        if (status == "all" or item.status == status)
        and (city == "all" or item.city == city)
        and (goods_type == "all" or item.type == goods_type)
        and (not text or text in f"{item.title}{item.guide_name}".lower())
    ]
    return ok({"list": data, "total": len(data), "counts": counts})


@router.post("/api/admin/goods/{goods_id}/status")
def set_goods_status(
    goods_id: str,
    payload: StatusIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    goods = db.get(Goods, goods_id)
    if not goods:
        raise not_found("商品不存在")
    if payload.status not in ("online", "offline", "pending", "forced"):
        raise bad_request("状态不合法")
    goods.status = payload.status
    goods.force_reason = payload.reason if payload.status == "forced" else ""
    action = {"online": "上线商品", "offline": "下架商品", "forced": "强制下线", "pending": "提交审核"}[payload.status]
    log_action(db, action, goods.title, payload.reason, _operator(admin))
    db.commit()
    return ok(goods_out(goods))


@router.post("/api/admin/goods/{goods_id}/recommend")
def toggle_goods_recommend(
    goods_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    goods = db.get(Goods, goods_id)
    if not goods:
        raise not_found("商品不存在")
    goods.recommended = not goods.recommended
    log_action(db, "设为首页推荐" if goods.recommended else "取消首页推荐", goods.title, "", _operator(admin))
    db.commit()
    return ok(goods_out(goods))


# ---------------- 社区内容 ----------------

@router.get("/api/admin/posts")
def admin_posts(
    status: str = "all",
    keyword: str = "",
    city: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Post).order_by(Post.created_at.desc()).all()
    counts = {
        key: len([item for item in rows if item.status == key])
        for key in ("published", "pending", "hidden", "rejected")
    }
    text = keyword.strip().lower()
    data = [
        post_out(db, item)
        for item in rows
        if (status == "all" or item.status == status)
        and (city == "all" or item.city == city)
        and (not text or text in f"{item.content}{item.author_name}".lower())
    ]
    return ok({"list": data, "total": len(data), "counts": counts})


@router.post("/api/admin/posts/{post_id}/review")
def review_post(
    post_id: str,
    payload: StatusIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    if payload.status not in ("published", "pending", "hidden", "rejected"):
        raise bad_request("状态不合法")
    post.status = payload.status
    if payload.reason:
        post.report_reason = payload.reason
    if payload.status == "hidden":
        post.recommended = False
    action = {"published": "通过内容", "rejected": "驳回内容", "hidden": "隐藏内容"}.get(
        payload.status, "审核内容"
    )
    log_action(db, action, post.author_name, payload.reason, _operator(admin))
    db.commit()
    return ok(post_out(db, post))


@router.post("/api/admin/posts/{post_id}/recommend")
def toggle_post_recommend(
    post_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    post.recommended = not post.recommended
    log_action(db, "社区内容推荐" if post.recommended else "取消内容推荐", post.author_name, "", _operator(admin))
    db.commit()
    return ok(post_out(db, post))


# ---------------- 用户 ----------------

@router.get("/api/admin/users")
def admin_users(
    keyword: str = "",
    status: str = "all",
    city: str = "all",
    page: int = 1,
    pageSize: int = 10,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(User).order_by(User.registered_at.desc()).all()
    text = keyword.strip().lower()
    filtered = [
        item
        for item in rows
        if (status == "all" or item.status == status)
        and (city == "all" or item.city == city)
        and (not text or text in f"{item.name}{item.phone}".lower())
    ]
    return _list_payload(
        [user_out(item) for item in _page(filtered, page, pageSize)],
        len(filtered),
        page,
        pageSize,
    )


@router.post("/api/admin/users/{user_id}/toggle-status")
def toggle_user_status(
    user_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if not user:
        raise not_found("用户不存在")
    user.status = "disabled" if user.status == "normal" else "normal"
    log_action(db, "恢复用户账号" if user.status == "normal" else "禁用用户账号", user.name, "", _operator(admin))
    db.commit()
    return ok(user_out(user))


# ---------------- 财务 ----------------

@router.get("/api/admin/withdrawals")
def admin_withdrawals(
    status: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Withdrawal).order_by(Withdrawal.applied_at.desc()).all()
    counts = {
        key: len([item for item in rows if item.status == key])
        for key in ("pending", "approved", "rejected")
    }
    data = [withdrawal_out(item) for item in rows if status == "all" or item.status == status]
    return ok({"list": data, "total": len(data), "counts": counts})


@router.post("/api/admin/withdrawals/{withdrawal_id}/approve")
def approve_withdrawal(
    withdrawal_id: str,
    admin: Admin = Depends(require_role("finance")),
    db: Session = Depends(get_db),
):
    record = db.get(Withdrawal, withdrawal_id)
    if not record:
        raise not_found("提现记录不存在")
    if record.status != "pending":
        raise bad_request("该提现已处理")
    record.status = "approved"
    record.handled_at = now_text()

    wallet = db.get(Wallet, record.guide_id)
    if wallet:
        wallet.frozen = money(max(0, wallet.frozen - record.amount))

    last = db.query(Transaction).order_by(Transaction.time.desc()).first()
    balance = money((last.balance if last else 0) - record.amount)
    db.add(
        Transaction(
            id=gen_id("TX"),
            type="expense",
            title=f"提现打款 · {record.guide_name}",
            amount=-record.amount,
            order_id=record.id,
            time=now_text(),
            balance=balance,
        )
    )
    log_action(db, "提现打款", record.guide_name, f"¥{record.amount:g}", _operator(admin))
    guide = db.get(Guide, record.guide_id)
    if guide and guide.user_id:
        push_notification(
            db,
            "user",
            "finance",
            "提现已到账",
            f"¥{record.amount:g} 已打款至{record.account}",
            "/pages/mine/wallet",
            guide.user_id,
        )
    db.commit()
    return ok(withdrawal_out(record))


@router.post("/api/admin/withdrawals/{withdrawal_id}/reject")
def reject_withdrawal(
    withdrawal_id: str,
    payload: ReasonIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    record = db.get(Withdrawal, withdrawal_id)
    if not record:
        raise not_found("提现记录不存在")
    if record.status != "pending":
        raise bad_request("该提现已处理")
    if not payload.reason.strip():
        raise bad_request("请填写驳回原因")
    record.status = "rejected"
    record.reason = payload.reason
    record.handled_at = now_text()

    wallet = db.get(Wallet, record.guide_id)
    if wallet:
        wallet.frozen = money(max(0, wallet.frozen - record.amount))
        wallet.balance = money(wallet.balance + record.amount)

    log_action(db, "驳回提现", record.guide_name, payload.reason, _operator(admin))
    guide = db.get(Guide, record.guide_id)
    if guide and guide.user_id:
        push_notification(
            db,
            "user",
            "finance",
            "提现申请被驳回",
            f"¥{record.amount:g} 已退回可用余额 · {payload.reason}",
            "/pages/mine/wallet",
            guide.user_id,
        )
    db.commit()
    return ok(withdrawal_out(record))


@router.get("/api/admin/transactions")
def admin_transactions(
    type: str = "all",
    page: int = 1,
    pageSize: int = 10,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    rows = db.query(Transaction).order_by(Transaction.time.desc()).all()
    filtered = [item for item in rows if type == "all" or item.type == type]
    return _list_payload(
        [transaction_out(item) for item in _page(filtered, page, pageSize)],
        len(filtered),
        page,
        pageSize,
    )


# ---------------- 城市运营 ----------------

@router.get("/api/admin/cities")
def admin_cities(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    rows = db.query(City).order_by(City.sort.asc()).all()
    return ok([city_out(item) for item in rows])


@router.post("/api/admin/cities")
def create_city(
    payload: CityIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if not payload.name.strip():
        raise bad_request("请填写城市名称")
    if db.query(City).filter(City.name == payload.name).first():
        raise bad_request("该城市已开通")
    city = City(
        id=f"city_{payload.pinyin or now_text().replace('-', '').replace(':', '').replace(' ', '')}",
        name=payload.name,
        letter=payload.name[0].upper(),
        pinyin=payload.pinyin or f"city{len(payload.name)}",
        hot=payload.hot,
        online=True,
        sort=0,
        goods_count=0,
        guide_count=0,
        gmv=0,
    )
    db.add(city)
    db.flush()
    for index, item in enumerate(db.query(City).order_by(City.sort.asc(), City.id.asc()).all(), start=1):
        item.sort = index
    log_action(db, "新增开通城市", payload.name, "", _operator(admin))
    db.commit()
    return ok(city_out(city))


@router.post("/api/admin/cities/{city_id}/toggle-online")
def toggle_city_online(
    city_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    city = db.get(City, city_id)
    if not city:
        raise not_found("城市不存在")
    city.online = not city.online
    if not city.online:
        city.hot = False
    log_action(db, "上线城市" if city.online else "下线城市", city.name, "", _operator(admin))
    db.commit()
    return ok(city_out(city))


@router.post("/api/admin/cities/{city_id}/toggle-hot")
def toggle_city_hot(
    city_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    city = db.get(City, city_id)
    if not city:
        raise not_found("城市不存在")
    city.hot = not city.hot
    if city.hot:
        city.online = True
    log_action(db, "设为热门城市" if city.hot else "取消热门城市", city.name, "", _operator(admin))
    db.commit()
    return ok(city_out(city))


@router.post("/api/admin/cities/{city_id}/move")
def move_city(
    city_id: str,
    direction: int = -1,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(City).order_by(City.sort.asc()).all()
    index = next((i for i, item in enumerate(rows) if item.id == city_id), -1)
    target = index + direction
    if index < 0 or target < 0 or target >= len(rows):
        return ok(False)
    rows[index], rows[target] = rows[target], rows[index]
    for position, item in enumerate(rows, start=1):
        item.sort = position
    db.commit()
    return ok(True)


# ---------------- 设置与通知 ----------------

@router.get("/api/admin/settings")
def get_settings(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    setting = db.get(Setting, 1)
    if not setting:
        raise not_found("配置不存在")
    return ok(settings_out(setting))


SETTING_FIELDS = {
    "platformName": "platform_name",
    "slogan": "slogan",
    "servicePhone": "service_phone",
    "serviceEmail": "service_email",
    "commissionRate": "commission_rate",
    "withdrawMin": "withdraw_min",
    "withdrawCycle": "withdraw_cycle",
    "autoCancelMinutes": "auto_cancel_minutes",
    "reviewSlaHours": "review_sla_hours",
    "notifyAudit": "notify_audit",
    "notifyWithdraw": "notify_withdraw",
    "notifyReport": "notify_report",
    "notifyWeekly": "notify_weekly",
}


@router.put("/api/admin/settings")
def save_settings(
    payload: SettingsIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    setting = db.get(Setting, 1)
    if not setting:
        raise not_found("配置不存在")
    patch = payload.model_dump(exclude_none=True)
    for key, value in patch.items():
        column = SETTING_FIELDS.get(key)
        if column:
            setattr(setting, column, value)
    log_action(db, "更新平台设置", "系统设置", " / ".join(patch.keys()), _operator(admin))
    db.commit()
    return ok(settings_out(setting))


@router.get("/api/admin/notifications")
def admin_notifications(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    rows = (
        db.query(Notification)
        .filter(Notification.audience == "admin")
        .order_by(Notification.time.desc())
        .all()
    )
    return ok([notification_out(item) for item in rows])


@router.post("/api/admin/notifications/read-all")
def admin_read_all(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    for item in db.query(Notification).filter(Notification.audience == "admin").all():
        item.read = True
    db.commit()
    return ok(True)


@router.get("/api/admin/refunds")
def list_refunds(
    status: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    """退款记录：取消已支付订单时自动生成，供运营核对。"""
    query = db.query(Refund)
    if status in ("processing", "success", "failed"):
        query = query.filter(Refund.status == status)
    rows = query.order_by(Refund.created_at.desc()).all()

    result = []
    for item in rows:
        order = db.get(Order, item.order_id)
        user = db.get(User, item.user_id)
        result.append(
            {
                "id": item.id,
                "orderId": item.order_id,
                "orderTitle": order.title if order else "",
                "userName": user.name if user else "",
                "userAvatar": user.avatar if user else "",
                "amount": item.amount,
                "reason": item.reason,
                "status": item.status,
                "tradeNo": item.trade_no,
                "createdAt": item.created_at,
                "handledAt": item.handled_at,
            }
        )
    return ok(result)


# ---------------- 优惠券管理 ----------------

def _admin_coupon_out(item: CouponTemplate, db: Session) -> dict:
    used = (
        db.query(UserCoupon)
        .filter(UserCoupon.template_id == item.id, UserCoupon.status == "used")
        .count()
    )
    return {
        "id": item.id,
        "name": item.name,
        "type": item.type,
        "value": item.value,
        "minAmount": item.min_amount,
        "total": item.total,
        "claimed": item.claimed,
        "used": used,
        "remaining": max(item.total - item.claimed, 0),
        "perUserLimit": item.per_user_limit,
        "startAt": item.start_at,
        "endAt": item.end_at,
        "status": item.status,
        "description": item.description,
        "createdAt": item.created_at,
    }


@router.get("/api/admin/coupons")
def admin_coupons(
    status: str = "all",
    keyword: str = "",
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(CouponTemplate)
    if status in ("active", "inactive"):
        query = query.filter(CouponTemplate.status == status)
    if keyword.strip():
        query = query.filter(CouponTemplate.name.like(f"%{keyword.strip()}%"))
    rows = query.order_by(CouponTemplate.created_at.desc()).all()
    all_rows = db.query(CouponTemplate).all()
    counts = {
        "all": len(all_rows),
        "active": len([row for row in all_rows if row.status == "active"]),
        "inactive": len([row for row in all_rows if row.status != "active"]),
    }
    items = [_admin_coupon_out(row, db) for row in _page(rows, page, page_size)]
    return _list_payload(items, len(rows), page, page_size, counts)


@router.post("/api/admin/coupons")
def create_coupon(
    payload: CouponIn,
    admin: Admin = Depends(require_role("operator")),
    db: Session = Depends(get_db),
):
    if not payload.name.strip():
        raise bad_request("请填写优惠券名称")
    if payload.value <= 0:
        raise bad_request("优惠金额必须大于 0")
    coupon_type = payload.type if payload.type in ("fixed", "percent") else "fixed"
    if coupon_type == "percent" and not 0 < payload.value < 100:
        raise bad_request("折扣需在 1-99 之间（如 85 表示 8.5 折）")
    if payload.startAt and payload.endAt and payload.startAt[:10] > payload.endAt[:10]:
        raise bad_request("结束时间不能早于开始时间")

    item = CouponTemplate(
        id=gen_id("CP"),
        name=payload.name.strip(),
        type=coupon_type,
        value=money(payload.value),
        min_amount=money(payload.minAmount),
        total=max(payload.total, 0),
        claimed=0,
        per_user_limit=max(payload.perUserLimit, 1),
        start_at=payload.startAt,
        end_at=payload.endAt,
        status="active",
        description=payload.description,
        created_at=now_text(),
    )
    db.add(item)
    log_action(db, "新建优惠券", item.name, f"{coupon_type} · {item.value:g}", _operator(admin))
    db.commit()
    return ok(_admin_coupon_out(item, db))


@router.post("/api/admin/coupons/{coupon_id}/toggle")
def toggle_coupon(
    coupon_id: str,
    admin: Admin = Depends(require_role("operator")),
    db: Session = Depends(get_db),
):
    item = db.get(CouponTemplate, coupon_id)
    if not item:
        raise not_found("优惠券不存在")
    item.status = "inactive" if item.status == "active" else "active"
    log_action(
        db,
        "启用优惠券" if item.status == "active" else "停用优惠券",
        item.name,
        "",
        _operator(admin),
    )
    db.commit()
    return ok(_admin_coupon_out(item, db))


# ---------------- 评价管理 ----------------

def _admin_review_out(db: Session, item: GoodsReview) -> dict:
    goods = db.get(Goods, item.goods_id)
    return {
        "id": item.id,
        "goodsId": item.goods_id,
        "goodsTitle": goods.title if goods else "",
        "guideName": goods.guide_name if goods else "",
        "orderId": item.order_id,
        "userName": item.name,
        "userAvatar": item.avatar,
        "rating": item.rating,
        "content": item.content,
        "images": item.images or [],
        "reply": item.reply,
        "repliedAt": item.replied_at,
        "status": item.status,
        "createdAt": item.created_at,
    }


@router.get("/api/admin/reviews")
def admin_reviews(
    rating: str = "all",
    status: str = "all",
    keyword: str = "",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(GoodsReview)
    if rating == "good":
        query = query.filter(GoodsReview.rating >= 4)
    elif rating == "mid":
        query = query.filter(GoodsReview.rating == 3)
    elif rating == "bad":
        query = query.filter(GoodsReview.rating <= 2)
    if status in ("visible", "hidden"):
        query = query.filter(GoodsReview.status == status)
    rows = query.order_by(GoodsReview.created_at.desc()).all()
    text = keyword.strip().lower()
    result = []
    for item in rows:
        data = _admin_review_out(db, item)
        if text and not any(
            text in str(field).lower()
            for field in (data["goodsTitle"], data["userName"], data["content"], data["guideName"])
        ):
            continue
        result.append(data)
    return ok(result)


@router.post("/api/admin/reviews/{review_id}/reply")
def admin_reply_review(
    review_id: str,
    payload: ReplyIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    review = db.get(GoodsReview, review_id)
    if not review:
        raise not_found("评价不存在")
    content = payload.content.strip()
    if not content:
        raise bad_request("请填写回复内容")

    review.reply = content
    review.replied_at = now_text()
    goods = db.get(Goods, review.goods_id)
    if review.user_id:
        push_notification(
            db,
            "user",
            "order",
            "平台回复了你的评价",
            f"{(goods.title if goods else '你的订单')}：{content[:60]}",
            f"/pages/goods/reviews?id={review.goods_id}",
            review.user_id,
        )
    log_action(db, "回复评价", review.id, content[:80], _operator(admin))
    db.commit()
    return ok(_admin_review_out(db, review))


@router.post("/api/admin/reviews/{review_id}/toggle")
def toggle_review(
    review_id: str,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    review = db.get(GoodsReview, review_id)
    if not review:
        raise not_found("评价不存在")
    review.status = "hidden" if review.status == "visible" else "visible"

    # 同步商品评分：只统计展示中的评价
    goods = db.get(Goods, review.goods_id)
    if goods:
        visible = (
            db.query(GoodsReview)
            .filter(GoodsReview.goods_id == goods.id, GoodsReview.status == "visible")
            .all()
        )
        goods.reviews_count = len(visible)
        if visible:
            goods.rating = round(sum(row.rating for row in visible) / len(visible), 1)

    log_action(
        db,
        "隐藏评价" if review.status == "hidden" else "恢复评价",
        review.id,
        goods.title if goods else "",
        _operator(admin),
    )
    db.commit()
    return ok(_admin_review_out(db, review))


# ---------------- 客服工单 ----------------

def _admin_feedback_out(db: Session, item: Feedback) -> dict:
    user = db.get(User, item.user_id)
    return {
        "id": item.id,
        "userId": item.user_id,
        "userName": user.name if user else item.name,
        "userAvatar": user.avatar if user else "",
        "contact": item.contact,
        "content": item.content,
        "reply": item.reply,
        "status": item.status,
        "createdAt": item.created_at,
        "handledAt": item.handled_at,
    }


@router.get("/api/admin/feedback")
def admin_feedback(
    status: str = "all",
    keyword: str = "",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(Feedback)
    if status in ("pending", "replied"):
        query = query.filter(Feedback.status == status)
    rows = query.order_by(Feedback.created_at.desc()).all()
    text = keyword.strip().lower()
    result = []
    for item in rows:
        data = _admin_feedback_out(db, item)
        if text and not any(
            text in str(field).lower()
            for field in (data["userName"], data["content"], data["contact"], data["reply"])
        ):
            continue
        result.append(data)
    return ok(result)


@router.post("/api/admin/feedback/{feedback_id}/reply")
def reply_feedback(
    feedback_id: str,
    payload: ReplyIn,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    item = db.get(Feedback, feedback_id)
    if not item:
        raise not_found("反馈不存在")
    content = payload.content.strip()
    if not content:
        raise bad_request("请填写回复内容")

    item.reply = content
    item.status = "replied"
    item.handled_at = now_text()
    push_notification(
        db,
        "user",
        "system",
        "客服已回复你的反馈",
        content[:60],
        "/pages/mine/feedback",
        item.user_id,
    )
    log_action(db, "回复用户反馈", item.id, content[:80], _operator(admin))
    db.commit()
    return ok(_admin_feedback_out(db, item))


# ---------------- 管理员账号与角色 ----------------

ROLE_KEYS = ("super", "operator", "finance")


def _account_out(item: Admin) -> dict:
    return {
        "id": item.id,
        "phone": item.phone,
        "name": item.name,
        "role": item.role,
        "roleKey": item.role_key,
        "roleName": ROLE_LABELS.get(item.role_key, item.role_key or "operator"),
        "avatar": item.avatar,
        "status": item.status,
        "createdAt": item.created_at,
    }


@router.get("/api/admin/accounts")
def list_accounts(
    db: Session = Depends(get_db),
    _: Admin = Depends(require_role("super")),
):
    rows = db.query(Admin).order_by(Admin.created_at.asc()).all()
    return ok([_account_out(item) for item in rows])


@router.post("/api/admin/accounts")
def create_account(
    payload: AccountIn,
    db: Session = Depends(get_db),
    admin: Admin = Depends(require_role("super")),
):
    phone = payload.phone.strip()
    if not phone:
        raise bad_request("请填写手机号")
    if payload.roleKey not in ROLE_KEYS:
        raise bad_request("角色不合法")
    if db.query(Admin).filter(Admin.phone == phone).first():
        raise bad_request("该手机号已开通运营权限")

    item = Admin(
        id=gen_id("admin_"),
        phone=phone,
        name=payload.name.strip() or f"运营{phone[-4:]}",
        role=ROLE_LABELS[payload.roleKey],
        role_key=payload.roleKey,
        avatar="/static/art/avatar-tourist.svg",
        status="normal",
        created_at=now_text(),
    )
    db.add(item)
    log_action(db, "新增管理员", item.name, ROLE_LABELS[payload.roleKey], _operator(admin))
    db.commit()
    return ok(_account_out(item))


@router.post("/api/admin/accounts/{account_id}/role")
def change_account_role(
    account_id: str,
    payload: RoleIn,
    db: Session = Depends(get_db),
    admin: Admin = Depends(require_role("super")),
):
    item = db.get(Admin, account_id)
    if not item:
        raise not_found("账号不存在")
    if payload.roleKey not in ROLE_KEYS:
        raise bad_request("角色不合法")
    if item.id == admin.id:
        raise bad_request("不能修改自己的角色")
    item.role_key = payload.roleKey
    item.role = ROLE_LABELS[payload.roleKey]
    log_action(db, "调整管理员角色", item.name, ROLE_LABELS[payload.roleKey], _operator(admin))
    db.commit()
    return ok(_account_out(item))


@router.post("/api/admin/accounts/{account_id}/toggle-status")
def toggle_account(
    account_id: str,
    db: Session = Depends(get_db),
    admin: Admin = Depends(require_role("super")),
):
    item = db.get(Admin, account_id)
    if not item:
        raise not_found("账号不存在")
    if item.id == admin.id:
        raise bad_request("不能禁用自己的账号")
    item.status = "disabled" if item.status == "normal" else "normal"
    log_action(db, "启用/禁用管理员", item.name, item.status, _operator(admin))
    db.commit()
    return ok(_account_out(item))


# ---------------- 数据导出 ----------------

ORDER_STATUS_TEXT = {0: "待支付", 1: "待服务", 2: "服务中", 3: "待评价", 4: "已完成", 5: "已取消"}


def _csv_cell(value) -> str:
    text = str(value if value is not None else "")
    if any(ch in text for ch in (",", '"', "\n", "\r")):
        return '"' + text.replace('"', '""') + '"'
    return text


def _csv_response(filename: str, header: list[str], rows: list[list]) -> Response:
    lines = [",".join(_csv_cell(item) for item in header)]
    lines.extend(",".join(_csv_cell(item) for item in row) for row in rows)
    # 加 BOM，保证 Excel 直接打开不乱码
    content = "\ufeff" + "\n".join(lines)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/api/admin/export/orders")
def export_orders(
    status: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(Order).order_by(Order.created_at.desc())
    if status.isdigit():
        query = query.filter(Order.status == int(status))
    rows = [
        [
            item.id,
            item.title,
            item.city,
            item.guide_name,
            item.tourist_name,
            item.amount,
            ORDER_STATUS_TEXT.get(item.status, item.status),
            item.appoint_date,
            item.created_at,
        ]
        for item in query.all()
    ]
    return _csv_response(
        "lvban-orders.csv",
        ["订单号", "服务内容", "城市", "地陪", "游客", "金额", "状态", "预约日期", "下单时间"],
        rows,
    )


@router.get("/api/admin/export/transactions")
def export_transactions(
    type: str = "all",
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(Transaction).order_by(Transaction.time.desc())
    if type in ("income", "expense"):
        query = query.filter(Transaction.type == type)
    rows = [
        [
            item.id,
            "收入" if item.type == "income" else "支出",
            item.title,
            item.amount,
            item.order_id,
            item.balance,
            item.time,
        ]
        for item in query.all()
    ]
    return _csv_response(
        "lvban-transactions.csv",
        ["流水号", "类型", "摘要", "金额", "关联单号", "账户余额", "时间"],
        rows,
    )


@router.get("/api/admin/audit-logs")
def admin_audit_logs(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return ok([audit_log_out(item) for item in rows])
