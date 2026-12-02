"""C 端接口：城市、地陪、商品、社区、订单、钱包、入驻、上传。"""
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user, require_guide
from app.api.serialize import (
    city_out,
    goods_out,
    guide_out,
    notification_out,
    order_out,
    post_out,
    review_out,
    settings_out,
    user_out,
    wallet_out,
    withdrawal_out,
)
from app.core.config import settings
from app.core.response import bad_request, not_found, ok, paged
from app.db.session import get_db
from app.models import (
    City,
    Comment,
    CouponTemplate,
    Favorite,
    Feedback,
    Footprint,
    Goods,
    GoodsReview,
    Guide,
    GuideApplication,
    GuideSchedule,
    Notification,
    Order,
    Payment,
    Post,
    PostLike,
    Refund,
    Setting,
    Transaction,
    User,
    UserCoupon,
    Wallet,
    WalletRecord,
    Withdrawal,
)
from app.payments import get_gateway
from app.schemas import (
    CommentIn,
    CouponIn,
    FeedbackIn,
    GoodsIn,
    GuideApplyIn,
    OrderIn,
    PostIn,
    ReasonIn,
    ReplyIn,
    RescheduleIn,
    ReviewIn,
    ScheduleIn,
    WithdrawIn,
)
from app.services import (
    add_timeline,
    consume_coupon,
    gen_id,
    gen_order_no,
    push_notification,
    release_coupon,
    settle_order,
)
from app.utils import money, now_text, today_text

router = APIRouter(tags=["C 端"])


# ---------------- 搜索 ----------------

@router.get("/api/search")
def search(
    keyword: str = "",
    city: str | None = None,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """全站搜索：同时匹配城市、地陪与服务，供 APP 搜索页使用。"""
    word = (keyword or "").strip()
    if not word:
        return ok({"keyword": "", "cities": [], "guides": [], "goods": []})

    cities = db.query(City).filter(City.name.contains(word)).limit(limit).all()

    guide_query = db.query(Guide).filter(
        Guide.status != "banned",
        (Guide.name.contains(word)) | (Guide.city.contains(word)) | (Guide.slogan.contains(word)),
    )
    goods_query = db.query(Goods).filter(
        Goods.status == "online",
        (Goods.title.contains(word)) | (Goods.city.contains(word)) | (Goods.type.contains(word)),
    )
    if city:
        guide_query = guide_query.filter(Guide.city == city)
        goods_query = goods_query.filter(Goods.city == city)

    guides = guide_query.order_by(Guide.rating.desc()).limit(limit).all()
    goods = goods_query.order_by(Goods.recommended.desc(), Goods.sold.desc()).limit(limit).all()
    return ok(
        {
            "keyword": word,
            "cities": [city_out(item) for item in cities],
            "guides": [guide_out(item) for item in guides],
            "goods": [goods_out(item) for item in goods],
        }
    )


# ---------------- 城市 ----------------

@router.get("/api/cities")
def list_cities(hot: int = 0, online: int = 0, db: Session = Depends(get_db)):
    query = db.query(City)
    if hot:
        query = query.filter(City.hot.is_(True))
    if online:
        query = query.filter(City.online.is_(True))
    rows = query.order_by(City.sort.asc()).all()
    return ok([city_out(item) for item in rows])


# ---------------- 地陪 ----------------

@router.get("/api/guides")
def list_guides(city: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Guide).filter(Guide.status != "banned")
    if city:
        query = query.filter(Guide.city == city)
    rows = query.order_by(Guide.rating.desc()).all()
    return ok([guide_out(item) for item in rows])


@router.post("/api/guides/apply")
def apply_guide(
    payload: GuideApplyIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pending = (
        db.query(GuideApplication)
        .filter(GuideApplication.user_id == user.id, GuideApplication.status == "pending")
        .first()
    )
    if pending:
        raise bad_request("资料审核中，请勿重复提交")
    application = GuideApplication(
        id=gen_id("AP"),
        user_id=user.id,
        name=payload.name,
        avatar=payload.avatar or user.avatar,
        phone=payload.phone,
        city=payload.city,
        years=payload.years,
        tags=payload.tags,
        intro=payload.intro,
        experience=payload.experience,
        docs=payload.docs,
        status="pending",
        submitted_at=now_text(),
    )
    db.add(application)
    db.commit()
    return ok({"id": application.id, "status": application.status})


@router.get("/api/guides/apply/status")
def apply_status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    application = (
        db.query(GuideApplication)
        .filter(GuideApplication.user_id == user.id)
        .order_by(GuideApplication.submitted_at.desc())
        .first()
    )
    if not application:
        return ok({"status": "none", "reason": "", "time": ""})
    return ok({"status": application.status, "reason": application.reason, "time": application.submitted_at})


@router.get("/api/guides/{guide_id}")
def get_guide(guide_id: str, db: Session = Depends(get_db)):
    guide = db.get(Guide, guide_id)
    if not guide:
        raise not_found("地陪不存在")
    return ok(guide_out(guide))


@router.get("/api/guides/{guide_id}/schedules")
def list_guide_schedules(guide_id: str, month: str = "", db: Session = Depends(get_db)):
    """查询地陪档期，month 传 YYYY-MM 时只返回该月。"""
    query = db.query(GuideSchedule).filter(GuideSchedule.guide_id == guide_id)
    if month:
        query = query.filter(GuideSchedule.date.like(f"{month}%"))
    rows = query.order_by(GuideSchedule.date.asc()).all()
    return ok([{"date": row.date, "status": row.status, "note": row.note} for row in rows])


@router.post("/api/guides/schedules")
def save_guide_schedule(
    payload: ScheduleIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """地陪设置某天可服务 / 休息。"""
    if payload.status not in ("open", "closed"):
        raise bad_request("档期状态只能是 open 或 closed")
    guide = require_guide(db, user)
    row = (
        db.query(GuideSchedule)
        .filter(GuideSchedule.guide_id == guide.id, GuideSchedule.date == payload.date)
        .first()
    )
    if row:
        row.status = payload.status
        row.note = payload.note
    else:
        row = GuideSchedule(
            guide_id=guide.id,
            date=payload.date,
            status=payload.status,
            note=payload.note,
        )
        db.add(row)
    db.commit()
    return ok({"date": row.date, "status": row.status, "note": row.note})


@router.get("/api/guides/me/summary")
def guide_overview(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """地陪数据看板：本月收入、订单与近 7 天趋势。"""
    guide = require_guide(db, user)
    orders = db.query(Order).filter(Order.guide_id == guide.id).all()
    month = now_text()[:7]
    month_orders = [item for item in orders if item.created_at[:7] == month]
    share = (100 - settings.commission_rate) / 100

    def income_of(items):
        return money(sum(item.amount * share for item in items if item.status in (3, 4)))

    today = datetime.now()
    trend = []
    for offset in range(6, -1, -1):
        day = (today - timedelta(days=offset)).strftime("%Y-%m-%d")
        day_orders = [item for item in orders if item.created_at[:10] == day]
        trend.append({"date": day[5:], "amount": income_of(day_orders), "orders": len(day_orders)})

    return ok(
        {
            "guideId": guide.id,
            "rating": guide.rating,
            "reviews": guide.reviews,
            "totalOrders": guide.orders,
            "totalIncome": guide.income,
            "monthIncome": income_of(month_orders),
            "monthOrders": len(month_orders),
            "pending": len([item for item in orders if item.status == 1]),
            "serving": len([item for item in orders if item.status == 2]),
            "toReview": len([item for item in orders if item.status == 3]),
            "completed": len([item for item in orders if item.status == 4]),
            "trend": trend,
        }
    )


# ---------------- 服务商品 ----------------

@router.get("/api/goods")
def list_goods(
    city: str | None = None,
    goods_type: str | None = Query(default=None, alias="type"),
    keyword: str | None = None,
    guideId: str | None = None,
    sort: str = "recommend",
    page: int = 1,
    pageSize: int = 20,
    mine: int = 0,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    query = db.query(Goods)
    if mine:
        if not user:
            raise bad_request("请先登录")
        query = query.filter(Goods.guide_id == require_guide(db, user).id)
    else:
        query = query.filter(Goods.status == "online")
    if city:
        query = query.filter(Goods.city == city)
    if guideId:
        query = query.filter(Goods.guide_id == guideId)
    if goods_type:
        query = query.filter(Goods.type == goods_type)
    if keyword:
        query = query.filter(Goods.title.contains(keyword))

    order_map = {
        "price_asc": (Goods.price.asc(),),
        "price_desc": (Goods.price.desc(),),
        "sales": (Goods.sold.desc(),),
        "rating": (Goods.rating.desc(),),
    }
    order_by = order_map.get(sort) or (Goods.recommended.desc(), Goods.sold.desc())
    total = query.count()
    rows = query.order_by(*order_by).offset((page - 1) * pageSize).limit(pageSize).all()
    return paged([goods_out(item) for item in rows], total, page, pageSize)


@router.get("/api/goods/{goods_id}")
def get_goods(
    goods_id: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    goods = db.get(Goods, goods_id)
    if not goods:
        raise not_found("商品不存在")
    favorited = False
    if user:
        favorited = (
            db.query(Favorite)
            .filter(Favorite.user_id == user.id, Favorite.goods_id == goods_id)
            .first()
            is not None
        )
    return ok({**goods_out(goods), "favorited": favorited})


@router.post("/api/goods/{goods_id}/favorite")
def toggle_favorite(
    goods_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """收藏 / 取消收藏服务。"""
    if not db.get(Goods, goods_id):
        raise not_found("商品不存在")
    row = (
        db.query(Favorite)
        .filter(Favorite.user_id == user.id, Favorite.goods_id == goods_id)
        .first()
    )
    if row:
        db.delete(row)
        db.commit()
        return ok({"favorited": False})
    db.add(Favorite(user_id=user.id, goods_id=goods_id, created_at=now_text()))
    db.commit()
    return ok({"favorited": True})


@router.get("/api/favorites")
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """我的收藏，按收藏时间倒序。"""
    rows = (
        db.query(Favorite)
        .filter(Favorite.user_id == user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    goods_ids = [item.goods_id for item in rows]
    if not goods_ids:
        return ok([])
    goods_map = {item.id: item for item in db.query(Goods).filter(Goods.id.in_(goods_ids)).all()}
    return ok([goods_out(goods_map[gid]) for gid in goods_ids if gid in goods_map])


@router.post("/api/footprints/{goods_id}")
def record_footprint(
    goods_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """记录浏览足迹：同一商品只保留最近一次浏览。"""
    if not db.get(Goods, goods_id):
        raise not_found("商品不存在")
    row = (
        db.query(Footprint)
        .filter(Footprint.user_id == user.id, Footprint.goods_id == goods_id)
        .first()
    )
    if row:
        row.viewed_at = now_text()
    else:
        db.add(Footprint(user_id=user.id, goods_id=goods_id, viewed_at=now_text()))
    db.commit()
    return ok(True)


@router.get("/api/footprints")
def list_footprints(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """浏览足迹，按最近浏览倒序。"""
    rows = (
        db.query(Footprint)
        .filter(Footprint.user_id == user.id)
        .order_by(Footprint.viewed_at.desc())
        .limit(60)
        .all()
    )
    goods_ids = [item.goods_id for item in rows]
    if not goods_ids:
        return ok([])
    goods_map = {item.id: item for item in db.query(Goods).filter(Goods.id.in_(goods_ids)).all()}
    result = []
    for item in rows:
        goods = goods_map.get(item.goods_id)
        if goods:
            result.append({**goods_out(goods), "viewedAt": item.viewed_at})
    return ok(result)


@router.delete("/api/footprints")
def clear_footprints(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(Footprint).filter(Footprint.user_id == user.id).delete()
    db.commit()
    return ok(True)


def _feedback_out(item: Feedback) -> dict:
    return {
        "id": item.id,
        "content": item.content,
        "contact": item.contact,
        "reply": item.reply,
        "status": item.status,
        "createdAt": item.created_at,
        "handledAt": item.handled_at,
    }


@router.post("/api/feedback")
def submit_feedback(
    payload: FeedbackIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """提交客服留言，进入运营端工单与通知。"""
    content = payload.content.strip()
    if not content:
        raise bad_request("请填写反馈内容")
    row = Feedback(
        id=gen_id("FB"),
        user_id=user.id,
        name=user.name,
        contact=payload.contact.strip() or user.phone,
        content=content,
        status="pending",
        created_at=now_text(),
    )
    db.add(row)
    push_notification(
        db,
        "admin",
        "content",
        "用户反馈",
        f"{user.name}（{row.contact}）：{content[:120]}",
        "/feedback",
        None,
    )
    db.commit()
    return ok(_feedback_out(row))


@router.get("/api/feedback/mine")
def my_feedback(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Feedback)
        .filter(Feedback.user_id == user.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return ok([_feedback_out(item) for item in rows])


@router.get("/api/goods/{goods_id}/reviews")
def list_goods_reviews(goods_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(GoodsReview)
        .filter(GoodsReview.goods_id == goods_id, GoodsReview.status == "visible")
        .order_by(GoodsReview.created_at.desc())
        .all()
    )
    return ok([review_out(item) for item in rows])


@router.post("/api/reviews/{review_id}/reply")
def reply_review(
    review_id: str,
    payload: ReplyIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """地陪回复自己商品下的评价。"""
    review = db.get(GoodsReview, review_id)
    if not review:
        raise not_found("评价不存在")
    goods = db.get(Goods, review.goods_id)
    guide = require_guide(db, user)
    if not goods or goods.guide_id != guide.id:
        raise bad_request("只能回复自己商品的评价")
    content = payload.content.strip()
    if not content:
        raise bad_request("请填写回复内容")

    review.reply = content
    review.replied_at = now_text()
    if review.user_id:
        push_notification(
            db,
            "user",
            "order",
            "地陪回复了你的评价",
            f"{goods.title}：{content[:60]}",
            f"/pages/goods/reviews?id={goods.id}",
            review.user_id,
        )
    db.commit()
    return ok(review_out(review))


@router.post("/api/goods")
def create_goods(
    payload: GoodsIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    guide = require_guide(db, user)
    goods = Goods(
        id=gen_id("svc_"),
        guide_id=guide.id,
        guide_name=guide.name,
        title=payload.title,
        type=payload.type,
        price=payload.price,
        unit=payload.unit,
        duration=payload.duration,
        city=payload.city or guide.city,
        region=payload.region or [payload.city or guide.city],
        cover=payload.cover,
        images=payload.images,
        tags=[],
        status="pending",
        description=payload.description,
        includes=payload.includes,
        excludes=payload.excludes,
        rules=payload.rules,
        notice=payload.notice,
        service_area=payload.serviceArea,
        created_at=now_text()[:10],
    )
    db.add(goods)
    guide.service_count += 1
    db.commit()
    return ok(goods_out(goods))


@router.put("/api/goods/{goods_id}")
def update_goods(
    goods_id: str,
    payload: GoodsIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goods = db.get(Goods, goods_id)
    if not goods:
        raise not_found("商品不存在")
    guide = require_guide(db, user)
    if goods.guide_id != guide.id:
        raise bad_request("只能编辑自己的服务")
    goods.title = payload.title
    goods.type = payload.type
    goods.price = payload.price
    goods.unit = payload.unit
    goods.duration = payload.duration
    goods.city = payload.city or goods.city
    goods.region = payload.region or goods.region
    goods.cover = payload.cover or goods.cover
    goods.images = payload.images or goods.images
    goods.description = payload.description
    goods.includes = payload.includes
    goods.excludes = payload.excludes
    goods.rules = payload.rules
    goods.notice = payload.notice
    goods.service_area = payload.serviceArea or goods.service_area
    goods.status = "pending"
    goods.force_reason = ""
    db.commit()
    return ok(goods_out(goods))


# ---------------- 社区 ----------------

@router.get("/api/posts")
def list_posts(
    city: str | None = None,
    page: int = 1,
    pageSize: int = 20,
    mine: int = 0,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    query = db.query(Post)
    if mine:
        if not user:
            raise bad_request("请先登录")
        query = query.filter(Post.user_id == user.id)
    elif user:
        query = query.filter(
            (Post.status == "published") | ((Post.status == "pending") & (Post.user_id == user.id))
        )
    else:
        query = query.filter(Post.status == "published")
    if city:
        query = query.filter(Post.city == city)
    total = query.count()
    rows = (
        query.order_by(Post.recommended.desc(), Post.created_at.desc())
        .offset((page - 1) * pageSize)
        .limit(pageSize)
        .all()
    )
    liked_ids = set()
    if user:
        liked_ids = {
            row.post_id for row in db.query(PostLike).filter(PostLike.user_id == user.id).all()
        }
    data = []
    for row in rows:
        item = post_out(db, row)
        item["liked"] = row.id in liked_ids
        data.append(item)
    return paged(data, total, page, pageSize)


@router.get("/api/posts/{post_id}")
def get_post(
    post_id: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    data = post_out(db, post, with_comments=True)
    liked = (
        db.query(PostLike).filter(PostLike.post_id == post_id, PostLike.user_id == user.id).first()
        if user
        else None
    )
    data["liked"] = bool(liked)
    return ok(data)


@router.post("/api/posts")
def create_post(
    payload: PostIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    guide = db.get(Guide, user.guide_id) if user.guide_id else None
    post = Post(
        id=gen_id("p_"),
        user_id=user.id,
        city=payload.city or (payload.location.split(" · ")[0] if payload.location else user.city),
        author_name=guide.name if guide else user.name,
        author_avatar=guide.avatar if guide else user.avatar,
        author_role="地陪" if guide else "游客",
        author_verified=bool(guide and guide.verified),
        content=payload.content,
        images=payload.images,
        location=payload.location,
        goods_id=payload.goodsId,
        likes=0,
        comment_count=0,
        status="pending",
        created_at=now_text(),
    )
    db.add(post)
    db.commit()
    data = post_out(db, post, with_comments=True)
    data["liked"] = False
    return ok(data)


@router.post("/api/posts/{post_id}/like")
def toggle_like(
    post_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    existing = (
        db.query(PostLike).filter(PostLike.post_id == post_id, PostLike.user_id == user.id).first()
    )
    if existing:
        db.delete(existing)
        post.likes = max(0, post.likes - 1)
        liked = False
    else:
        db.add(PostLike(post_id=post_id, user_id=user.id))
        post.likes += 1
        liked = True
    db.commit()
    return ok({"liked": liked, "likes": post.likes})


@router.post("/api/posts/{post_id}/comments")
def create_comment(
    post_id: str,
    payload: CommentIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    guide = db.get(Guide, user.guide_id) if user.guide_id else None
    name = guide.name if guide else user.name
    avatar = guide.avatar if guide else user.avatar
    db.add(
        Comment(
            id=gen_id("c_"),
            post_id=post_id,
            user_id=user.id,
            parent_id=payload.parentId or None,
            reply_to=payload.replyTo,
            user_name=name,
            user_avatar=avatar,
            content=payload.content,
            created_at=now_text(),
        )
    )
    db.flush()
    post.comment_count = db.query(Comment).filter(Comment.post_id == post_id).count()
    db.commit()
    return ok(post_out(db, post, with_comments=True))


@router.post("/api/posts/{post_id}/report")
def report_post(
    post_id: str,
    payload: ReasonIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """举报社区内容，运营端会在审核列表看到举报次数与原因。"""
    post = db.get(Post, post_id)
    if not post:
        raise not_found("动态不存在")
    if not payload.reason.strip():
        raise bad_request("请填写举报原因")
    post.reports += 1
    post.report_reason = payload.reason
    db.commit()
    return ok({"reports": post.reports})


# ---------------- 优惠券 ----------------

def _coupon_template_out(item: CouponTemplate) -> dict:
    return {
        "id": item.id,
        "name": item.name,
        "type": item.type,
        "value": item.value,
        "minAmount": item.min_amount,
        "total": item.total,
        "claimed": item.claimed,
        "remaining": max(item.total - item.claimed, 0),
        "perUserLimit": item.per_user_limit,
        "startAt": item.start_at,
        "endAt": item.end_at,
        "status": item.status,
        "description": item.description,
    }


def _coupon_invalid_reason(item: CouponTemplate) -> str:
    """返回券当前不可用的原因：not_started / expired，可用时为空字符串。"""
    today = today_text()
    if item.start_at and today < item.start_at[:10]:
        return "not_started"
    if item.end_at and today > item.end_at[:10]:
        return "expired"
    return ""


def _coupon_discount(item: CouponTemplate, amount: float) -> float:
    """按券类型计算抵扣金额，最高不超过订单金额。"""
    if item.type == "percent":
        value = amount * (100 - item.value) / 100
    else:
        value = item.value
    return money(min(max(value, 0), amount))


def _user_coupon_out(item: UserCoupon, tpl: CouponTemplate | None, today: str) -> dict:
    status = "unused" if item.status == "locked" else item.status
    if tpl and status == "unused" and tpl.end_at and today > tpl.end_at[:10]:
        status = "expired"
    data = {
        "id": item.id,
        "templateId": item.template_id,
        "status": status,
        "receivedAt": item.received_at,
        "usedAt": item.used_at,
        "orderId": item.order_id,
    }
    if tpl:
        data.update(
            {
                "name": tpl.name,
                "type": tpl.type,
                "value": tpl.value,
                "minAmount": tpl.min_amount,
                "startAt": tpl.start_at,
                "endAt": tpl.end_at,
                "description": tpl.description,
            }
        )
    return data


@router.get("/api/coupons")
def list_coupon_templates(
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """领券中心：可领取的优惠券模板。"""
    rows = (
        db.query(CouponTemplate)
        .filter(CouponTemplate.status == "active")
        .order_by(CouponTemplate.value.desc(), CouponTemplate.created_at.desc())
        .all()
    )
    today = today_text()
    result = []
    for item in rows:
        invalid = _coupon_invalid_reason(item)
        if invalid == "expired":
            continue
        data = _coupon_template_out(item)
        mine = 0
        if user:
            mine = (
                db.query(UserCoupon)
                .filter(UserCoupon.template_id == item.id, UserCoupon.user_id == user.id)
                .count()
            )
        sold_out = item.total > 0 and item.claimed >= item.total
        data["mineCount"] = mine
        data["soldOut"] = sold_out
        data["notStarted"] = invalid == "not_started"
        data["canClaim"] = (not sold_out) and (not data["notStarted"]) and mine < item.per_user_limit
        result.append(data)
    return ok(result)


@router.post("/api/coupons/{template_id}/claim")
def claim_coupon(
    template_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    template = db.get(CouponTemplate, template_id)
    if not template or template.status != "active":
        raise not_found("优惠券不存在")
    invalid = _coupon_invalid_reason(template)
    if invalid == "not_started":
        raise bad_request("优惠券尚未开始领取")
    if invalid == "expired":
        raise bad_request("优惠券已过期")
    if template.total > 0 and template.claimed >= template.total:
        raise bad_request("优惠券已被领完")
    mine = (
        db.query(UserCoupon)
        .filter(UserCoupon.template_id == template.id, UserCoupon.user_id == user.id)
        .count()
    )
    if mine >= template.per_user_limit:
        raise bad_request("已达到该券领取上限")

    item = UserCoupon(
        id=gen_id("UC"),
        template_id=template.id,
        user_id=user.id,
        status="unused",
        received_at=now_text(),
    )
    template.claimed += 1
    db.add(item)
    db.commit()
    return ok(_user_coupon_out(item, template, today_text()))


@router.get("/api/coupons/mine")
def my_coupons(
    status: str = "all",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(UserCoupon)
        .filter(UserCoupon.user_id == user.id)
        .order_by(UserCoupon.received_at.desc())
        .all()
    )
    today = today_text()
    result = []
    for item in rows:
        template = db.get(CouponTemplate, item.template_id)
        data = _user_coupon_out(item, template, today)
        if status != "all" and data["status"] != status:
            continue
        result.append(data)
    return ok(result)


@router.get("/api/coupons/usable")
def usable_coupons(
    amount: float = 0,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """下单页可用券：按抵扣金额从高到低。"""
    rows = (
        db.query(UserCoupon)
        .filter(UserCoupon.user_id == user.id, UserCoupon.status.in_(("unused", "locked")))
        .all()
    )
    today = today_text()
    result = []
    for item in rows:
        if item.status == "locked":
            continue
        template = db.get(CouponTemplate, item.template_id)
        if not template or template.status != "active" or _coupon_invalid_reason(template):
            continue
        if amount < template.min_amount:
            continue
        data = _user_coupon_out(item, template, today)
        data["discount"] = _coupon_discount(template, amount)
        result.append(data)
    result.sort(key=lambda row: row["discount"], reverse=True)
    return ok(result)


# ---------------- 订单 ----------------

@router.get("/api/orders")
def list_orders(
    status: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Order).filter(Order.user_id == user.id)
    if status is not None:
        query = query.filter(Order.status == status)
    rows = query.order_by(Order.created_at.desc()).all()
    return ok([order_out(db, item) for item in rows])


@router.get("/api/orders/{order_id}")
def get_order(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise not_found("订单不存在")
    _assert_access(db, order, user)
    data = order_out(db, order)
    refund = (
        db.query(Refund)
        .filter(Refund.order_id == order.id)
        .order_by(Refund.created_at.desc())
        .first()
    )
    if refund:
        data["refund"] = {
            "id": refund.id,
            "amount": refund.amount,
            "status": refund.status,
            "reason": refund.reason,
            "tradeNo": refund.trade_no,
            "createdAt": refund.created_at,
            "handledAt": refund.handled_at,
        }
    return ok(data)


@router.post("/api/orders")
def create_order(
    payload: OrderIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goods = db.get(Goods, payload.goodsId)
    if not goods:
        raise not_found("商品不存在")
    if payload.people < 1:
        raise bad_request("出行人数至少 1 人")
    guide = db.get(Guide, goods.guide_id)

    # 地陪档期校验：该日期设为休息时不允许下单
    schedule = (
        db.query(GuideSchedule)
        .filter(GuideSchedule.guide_id == goods.guide_id, GuideSchedule.date == payload.date)
        .first()
    )
    if schedule and schedule.status == "closed":
        raise bad_request("该日期地陪已休息，请选择其他日期")

    origin = money(goods.price * payload.people) if goods.unit == "/ 人" else goods.price
    coupon: UserCoupon | None = None
    discount = 0.0
    if payload.couponId:
        coupon = db.get(UserCoupon, payload.couponId)
        if not coupon or coupon.user_id != user.id:
            raise bad_request("优惠券不存在")
        if coupon.status != "unused":
            raise bad_request("优惠券不可用，请重新选择")
        template = db.get(CouponTemplate, coupon.template_id)
        if not template or template.status != "active":
            raise bad_request("优惠券已失效")
        invalid = _coupon_invalid_reason(template)
        if invalid == "expired":
            raise bad_request("优惠券已过期")
        if invalid == "not_started":
            raise bad_request("优惠券尚未生效")
        if origin < template.min_amount:
            raise bad_request(f"订单满 ¥{template.min_amount:g} 才可使用该券")
        discount = _coupon_discount(template, origin)
    amount = money(origin - discount)

    order = Order(
        id=gen_order_no(db),
        user_id=user.id,
        goods_id=goods.id,
        guide_id=goods.guide_id,
        guide_name=guide.name if guide else goods.guide_name,
        guide_avatar=guide.avatar if guide else "",
        guide_phone=guide.phone if guide else "",
        tourist_name=user.name,
        tourist_avatar=user.avatar,
        tourist_phone=user.phone,
        title=goods.title,
        cover=goods.cover,
        type=goods.type,
        city=goods.city,
        unit=goods.unit,
        amount=amount,
        discount=discount,
        coupon_id=coupon.id if coupon else "",
        people=payload.people,
        status=0,
        channel="微信支付",
        note=payload.note,
        appoint_date=payload.date,
        address=payload.address or goods.service_area,
        created_at=now_text(),
    )
    db.add(order)
    db.flush()
    if coupon:
        coupon.status = "locked"
        coupon.order_id = order.id
    add_timeline(db, order.id, "订单创建", f"游客 · {user.name}")
    db.commit()
    return ok(order_out(db, order))


def _order_or_404(db: Session, order_id: str) -> Order:
    order = db.get(Order, order_id)
    if not order:
        raise not_found("订单不存在")
    return order


def _assert_access(db: Session, order: Order, user: User) -> None:
    if order.user_id == user.id:
        return
    if require_guide(db, user).id == order.guide_id:
        return
    raise bad_request("无权操作该订单")


@router.post("/api/orders/{order_id}/pay")
def pay_order(
    order_id: str,
    channel: str = "微信支付",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)

    # 幂等：已支付成功的订单重复请求直接返回，不重复扣款
    paid = db.query(Payment).filter(Payment.order_id == order.id, Payment.status == "paid").first()
    if paid:
        return ok(order_out(db, order))
    if order.status != 0:
        raise bad_request("当前订单不可支付")

    result = get_gateway().charge(order.id, order.amount, channel)
    if not result.success:
        raise bad_request(result.message or "支付失败，请稍后重试")

    db.add(
        Payment(
            id=gen_id("PAY"),
            order_id=order.id,
            user_id=order.user_id,
            channel=channel,
            amount=order.amount,
            status="paid",
            trade_no=result.trade_no,
            created_at=now_text(),
            paid_at=now_text(),
        )
    )
    order.status = 1
    order.channel = channel
    consume_coupon(db, order)
    add_timeline(db, order.id, "支付成功", channel)
    push_notification(
        db,
        "user",
        "order",
        "订单支付成功",
        f"{order.title} · 等待地陪开始服务",
        f"/pages/order/detail?id={order.id}",
        order.user_id,
    )
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/cancel")
def cancel_order(
    order_id: str,
    reason: str = "游客取消",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)
    if order.status not in (0, 1):
        raise bad_request("当前订单不可取消")

    refund_note = ""
    if order.status == 1:
        # 已支付订单取消：生成退款单并原路退回
        payment = db.query(Payment).filter(Payment.order_id == order.id, Payment.status == "paid").first()
        existing = db.query(Refund).filter(Refund.order_id == order.id).first()
        if existing:
            refund_note = "，退款已提交"
        elif payment:
            result = get_gateway().refund(order.id, payment.amount, reason)
            db.add(
                Refund(
                    id=gen_id("RF"),
                    order_id=order.id,
                    payment_id=payment.id,
                    user_id=order.user_id,
                    amount=payment.amount,
                    reason=reason,
                    status="success" if result.success else "failed",
                    trade_no=result.trade_no,
                    created_at=now_text(),
                    handled_at=now_text() if result.success else "",
                )
            )
            if result.success:
                payment.status = "refunded"
                last = db.query(Transaction).order_by(Transaction.time.desc()).first()
                balance = money((last.balance if last else 0) - payment.amount)
                db.add(
                    Transaction(
                        id=gen_id("TX"),
                        type="expense",
                        title=f"订单退款 · {order.title}",
                        amount=-payment.amount,
                        order_id=order.id,
                        time=now_text(),
                        balance=balance,
                    )
                )
                refund_note = f"，已退款 ¥{payment.amount:g}"
            else:
                refund_note = "，退款处理中"
        else:
            refund_note = "，未找到支付记录"

    order.status = 5
    release_coupon(db, order)
    add_timeline(db, order.id, "订单取消", reason)
    push_notification(
        db,
        "user",
        "order",
        "订单已取消",
        f"{order.title} · {reason}{refund_note}",
        f"/pages/order/detail?id={order.id}",
        order.user_id,
    )
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/accept")
def accept_order(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """地陪确认接单；重复接单幂等返回。"""
    order = _order_or_404(db, order_id)
    guide = require_guide(db, user)
    if order.guide_id != guide.id:
        raise bad_request("只能操作自己的订单")
    if order.status != 1:
        raise bad_request("当前订单不可接单")
    if order.accepted:
        return ok(order_out(db, order))

    order.accepted = True
    order.accepted_at = now_text()
    add_timeline(db, order.id, "地陪已接单", f"地陪 · {order.guide_name}")
    push_notification(
        db,
        "user",
        "order",
        "地陪已接单",
        f"{order.title} · 地陪已确认，请按约定时间出行",
        f"/pages/order/detail?id={order.id}",
        order.user_id,
    )
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/start")
def start_service(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)
    if order.status != 1:
        raise bad_request("只有待服务订单可以开始服务")
    order.status = 2
    add_timeline(db, order.id, "开始服务", f"地陪 · {order.guide_name}")
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/finish")
def finish_service(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)
    if order.status != 2:
        raise bad_request("只有服务中的订单可以完成")
    order.status = 3
    add_timeline(db, order.id, "服务结束", f"地陪 · {order.guide_name}")

    goods = db.get(Goods, order.goods_id)
    if goods:
        goods.sold += 1

    buyer = db.get(User, order.user_id)
    if buyer:
        settle_order(db, order, buyer)

    push_notification(
        db,
        "user",
        "order",
        "服务已完成",
        f"{order.title} · 去评价这次体验",
        f"/pages/order/rate?id={order.id}",
        order.user_id,
    )
    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/review")
def review_order(
    order_id: str,
    payload: ReviewIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)
    if order.status != 3:
        raise bad_request("只有待评价订单可以评价")
    order.status = 4
    order.rating = max(1, min(5, payload.rating))
    order.review = payload.content
    order.reviewed = True
    add_timeline(db, order.id, "评价完成", f"游客 · {user.name}")

    goods = db.get(Goods, order.goods_id)
    if goods:
        total = goods.reviews_count
        goods.rating = round((goods.rating * total + order.rating) / (total + 1), 1)
        goods.reviews_count = total + 1
        db.add(
            GoodsReview(
                id=gen_id("r_"),
                goods_id=goods.id,
                order_id=order.id,
                user_id=user.id,
                name=user.name,
                avatar=user.avatar,
                rating=order.rating,
                content=payload.content,
                tags=[],
                images=payload.images or [],
                created_at=now_text(),
            )
        )

    # 兼容历史订单：服务结束时未结算的，评价时补一次，避免地陪收入缺失
    settled = (
        db.query(WalletRecord)
        .filter(WalletRecord.order_id == order.id, WalletRecord.type == "income")
        .first()
    )
    if not settled:
        settle_order(db, order, user)

    db.commit()
    return ok(order_out(db, order))


@router.post("/api/orders/{order_id}/reschedule")
def reschedule_order(
    order_id: str,
    payload: RescheduleIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """待服务订单改期：校验地陪档期后更新预约日期。"""
    order = _order_or_404(db, order_id)
    _assert_access(db, order, user)
    if order.status != 1:
        raise bad_request("只有待服务订单可以改期")
    if not payload.date:
        raise bad_request("请选择新的预约日期")

    schedule = (
        db.query(GuideSchedule)
        .filter(GuideSchedule.guide_id == order.guide_id, GuideSchedule.date == payload.date)
        .first()
    )
    if schedule and schedule.status == "closed":
        raise bad_request("该日期地陪已休息，请选择其他日期")

    previous = order.appoint_date
    order.appoint_date = payload.date
    add_timeline(db, order.id, "订单改期", f"{previous} → {payload.date}")
    push_notification(
        db,
        "user",
        "order",
        "订单已改期",
        f"{order.title} · {previous} → {payload.date}",
        f"/pages/order/detail?id={order.id}",
        order.user_id,
    )
    db.commit()
    return ok(order_out(db, order))


# ---------------- 钱包 ----------------

@router.get("/api/wallet")
def get_wallet(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    guide = require_guide(db, user)
    wallet = db.get(Wallet, guide.id)
    if not wallet:
        wallet = Wallet(guide_id=guide.id, balance=0, frozen=0, total_income=0, withdraw_min=50)
        db.add(wallet)
        db.commit()
    return ok(wallet_out(db, wallet))


@router.get("/api/wallet/records")
def list_wallet_records(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    guide = require_guide(db, user)
    rows = (
        db.query(WalletRecord)
        .filter(WalletRecord.guide_id == guide.id)
        .order_by(WalletRecord.created_at.desc())
        .all()
    )
    from app.api.serialize import wallet_record_out

    return ok([wallet_record_out(item) for item in rows])


@router.get("/api/wallet/statement")
def wallet_statement(
    month: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """地陪月度对账单：收入、支出与逐条明细。"""
    guide = require_guide(db, user)
    target = month or now_text()[:7]
    records = (
        db.query(WalletRecord)
        .filter(WalletRecord.guide_id == guide.id, WalletRecord.created_at.like(f"{target}%"))
        .order_by(WalletRecord.created_at.desc())
        .all()
    )
    income = money(sum(item.amount for item in records if item.amount > 0))
    expense = money(sum(-item.amount for item in records if item.amount < 0))
    return ok(
        {
            "month": target,
            "income": income,
            "expense": expense,
            "net": money(income - expense),
            "count": len(records),
            "records": [
                {
                    "id": item.id,
                    "title": item.title,
                    "amount": item.amount,
                    "status": item.status,
                    "time": item.created_at,
                    "orderId": item.order_id,
                }
                for item in records
            ],
        }
    )


@router.get("/api/wallet/withdrawals")
def list_my_withdrawals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    guide = require_guide(db, user)
    rows = (
        db.query(Withdrawal)
        .filter(Withdrawal.guide_id == guide.id)
        .order_by(Withdrawal.applied_at.desc())
        .all()
    )
    return ok([withdrawal_out(item) for item in rows])


@router.post("/api/wallet/withdrawals")
def create_withdrawal(
    payload: WithdrawIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    guide = require_guide(db, user)
    wallet = db.get(Wallet, guide.id)
    if not wallet:
        raise bad_request("钱包尚未开通")
    amount = money(payload.amount)
    if amount <= 0:
        raise bad_request("请输入提现金额")
    if amount < wallet.withdraw_min:
        raise bad_request(f"单笔提现最低 {wallet.withdraw_min:g} 元")
    if amount > wallet.balance:
        raise bad_request("提现金额超出可用余额")

    wallet.balance = money(wallet.balance - amount)
    wallet.frozen = money(wallet.frozen + amount)
    record = Withdrawal(
        id=gen_id("WD"),
        guide_id=guide.id,
        guide_name=guide.name,
        avatar=guide.avatar,
        amount=amount,
        account=payload.account,
        account_no=payload.accountNo or f"{guide.phone[:3]}****{guide.phone[-4:]}",
        status="pending",
        applied_at=now_text(),
    )
    db.add(record)
    db.add(
        WalletRecord(
            id=gen_id("w"),
            guide_id=guide.id,
            type="expense",
            title=f"提现到{payload.account}",
            amount=-amount,
            order_id=record.id,
            status="审核中",
            created_at=now_text(),
        )
    )
    db.commit()
    return ok({"id": record.id, "status": record.status})


# ---------------- 其他 ----------------

def _user_notifications(db: Session, user: User):
    """当前用户可见的通知：user 受众 + 本人专属或广播。"""
    return db.query(Notification).filter(
        Notification.audience == "user",
        (Notification.user_id.is_(None)) | (Notification.user_id == user.id),
    )


@router.get("/api/notifications")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = _user_notifications(db, user).order_by(Notification.time.desc()).all()
    return ok([notification_out(item) for item in rows])


@router.post("/api/notifications/read-all")
def read_all_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for item in _user_notifications(db, user).all():
        item.read = True
    db.commit()
    return ok(True)


@router.post("/api/notifications/{notification_id}/read")
def read_notification(
    notification_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.get(Notification, notification_id)
    if not item or item.audience != "user":
        raise not_found("通知不存在")
    if item.user_id and item.user_id != user.id:
        raise not_found("通知不存在")
    item.read = True
    db.commit()
    db.refresh(item)
    return ok(notification_out(item))


@router.get("/api/settings/public")
def public_settings(db: Session = Depends(get_db)):
    setting = db.get(Setting, 1)
    if not setting:
        raise not_found("配置不存在")
    data = settings_out(setting)
    return ok(
        {
            "platformName": data["platformName"],
            "slogan": data["slogan"],
            "servicePhone": data["servicePhone"],
            "serviceEmail": data["serviceEmail"],
            "withdrawMin": data["withdrawMin"],
            "commissionRate": data["commissionRate"],
        }
    )


ALLOWED_IMAGE_SUFFIX = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


@router.post("/api/uploads")
async def upload_file(file: UploadFile = File(...), user: User = Depends(get_current_user)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_IMAGE_SUFFIX:
        raise bad_request("仅支持 jpg / png / webp / gif 格式的图片")
    data = await file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise bad_request("图片大小不能超过 5MB")
    if not data:
        raise bad_request("上传内容为空")
    name = f"{uuid.uuid4().hex}{suffix}"
    (settings.upload_dir / name).write_bytes(data)
    return ok({"url": f"/uploads/{name}"})
