"""数据库对象 → 前端可直接消费的结构（camelCase）。"""
from sqlalchemy.orm import Session

from app.models import (
    AuditLog,
    City,
    Comment,
    Goods,
    GoodsReview,
    Guide,
    GuideApplication,
    Notification,
    Order,
    OrderTimeline,
    Post,
    Setting,
    Transaction,
    User,
    Wallet,
    WalletRecord,
    Withdrawal,
)


def guide_out(g: Guide) -> dict:
    return {
        "id": g.id,
        "name": g.name,
        "avatar": g.avatar,
        "city": g.city,
        "phone": g.phone,
        "rating": g.rating,
        "reviews": g.reviews,
        "years": g.years,
        "verified": g.verified,
        "slogan": g.slogan,
        "tags": g.tags or [],
        "orders": g.orders,
        "income": g.income,
        "status": g.status,
        "joinedAt": g.joined_at,
        "serviceCount": g.service_count,
    }


def city_out(c: City) -> dict:
    return {
        "id": c.id,
        "name": c.name,
        "letter": c.letter,
        "pinyin": c.pinyin,
        "hot": c.hot,
        "online": c.online,
        "sort": c.sort,
        "goodsCount": c.goods_count,
        "guideCount": c.guide_count,
        "gmv": c.gmv,
    }


def goods_out(g: Goods) -> dict:
    return {
        "id": g.id,
        "guideId": g.guide_id,
        "guideName": g.guide_name,
        "title": g.title,
        "type": g.type,
        "price": g.price,
        "unit": g.unit,
        "duration": g.duration,
        "city": g.city,
        "region": g.region or [],
        "cover": g.cover,
        "images": g.images or [],
        "tags": g.tags or [],
        "sold": g.sold,
        "rating": g.rating,
        "reviews": g.reviews_count,
        "reviewCount": g.reviews_count,
        "status": g.status,
        "online": g.status == "online",
        "forcedOff": g.status == "forced",
        "recommended": g.recommended,
        "desc": g.description,
        "includes": g.includes or [],
        "excludes": g.excludes or [],
        "rules": g.rules or [],
        "notice": g.notice,
        "serviceArea": g.service_area,
        "distance": g.distance,
        "createdAt": g.created_at,
        "forceReason": g.force_reason,
    }


def review_out(r: GoodsReview) -> dict:
    return {
        "id": r.id,
        "goodsId": r.goods_id,
        "name": r.name,
        "avatar": r.avatar,
        "rating": r.rating,
        "content": r.content,
        "tags": r.tags or [],
        "images": r.images or [],
        "reply": r.reply or "",
        "repliedAt": r.replied_at or "",
        "time": r.created_at,
    }


def comment_tree(db: Session, post: Post) -> list:
    rows = (
        db.query(Comment)
        .filter(Comment.post_id == post.id)
        .order_by(Comment.created_at.asc())
        .all()
    )
    top = [row for row in rows if not row.parent_id]
    replies: dict[str, list] = {}
    for row in rows:
        if row.parent_id:
            replies.setdefault(row.parent_id, []).append(row)

    def reply_out(row: Comment) -> dict:
        return {
            "id": row.id,
            "user": row.user_name,
            "avatar": row.user_avatar,
            "replyTo": row.reply_to,
            "content": row.content,
            "time": row.created_at,
        }

    return [
        {
            "id": item.id,
            "user": item.user_name,
            "avatar": item.user_avatar,
            "content": item.content,
            "time": item.created_at,
            "replies": [reply_out(reply) for reply in replies.get(item.id, [])],
        }
        for item in top
    ]


def post_out(db: Session, p: Post, with_comments: bool = False) -> dict:
    data = {
        "id": p.id,
        "city": p.city,
        "author": {
            "name": p.author_name,
            "avatar": p.author_avatar,
            "role": p.author_role,
            "verified": p.author_verified,
        },
        "content": p.content,
        "images": p.images or [],
        "location": p.location,
        "goodsId": p.goods_id,
        "likes": p.likes,
        "commentCount": p.comment_count,
        "time": p.created_at,
        "status": p.status,
        "reports": p.reports,
        "reportReason": p.report_reason,
        "recommended": p.recommended,
    }
    if with_comments:
        data["comments"] = comment_tree(db, p)
    return data


def order_out(db: Session, o: Order) -> dict:
    timeline = (
        db.query(OrderTimeline)
        .filter(OrderTimeline.order_id == o.id)
        .order_by(OrderTimeline.id.asc())
        .all()
    )
    return {
        "id": o.id,
        "goodsId": o.goods_id,
        "title": o.title,
        "cover": o.cover,
        "type": o.type,
        "city": o.city,
        "unit": o.unit,
        "amount": o.amount,
        "price": o.amount,
        "discount": o.discount,
        "couponId": o.coupon_id,
        "people": o.people,
        "status": o.status,
        "accepted": bool(o.accepted),
        "acceptedAt": o.accepted_at,
        "channel": o.channel,
        "note": o.note,
        "createdAt": o.created_at,
        "appointDate": o.appoint_date,
        "date": o.appoint_date,
        "address": o.address,
        "guide": {
            "id": o.guide_id,
            "name": o.guide_name,
            "avatar": o.guide_avatar,
            "phone": o.guide_phone,
        },
        "tourist": {
            "name": o.tourist_name,
            "avatar": o.tourist_avatar,
            "phone": o.tourist_phone,
        },
        "rating": o.rating,
        "review": o.review,
        "reviewed": o.reviewed,
        "timeline": [
            {"label": row.label, "time": row.time, "operator": row.operator} for row in timeline
        ],
    }


def user_out(u: User) -> dict:
    return {
        "id": u.id,
        "name": u.name,
        "avatar": u.avatar,
        "phone": u.phone,
        "gender": u.gender,
        "role": u.role,
        "city": u.city,
        "level": u.level,
        "status": u.status,
        "bio": u.bio,
        "badge": u.badge,
        "guideId": u.guide_id,
        "registeredAt": u.registered_at,
        "lastActive": u.last_active,
        "orderCount": u.order_count,
        "spent": u.spent,
    }


def application_out(a: GuideApplication) -> dict:
    return {
        "id": a.id,
        "name": a.name,
        "avatar": a.avatar,
        "phone": a.phone,
        "city": a.city,
        "years": a.years,
        "tags": a.tags or [],
        "intro": a.intro,
        "experience": a.experience,
        "docs": a.docs or [],
        "status": a.status,
        "submittedAt": a.submitted_at,
        "reviewer": a.reviewer,
        "reviewedAt": a.reviewed_at,
        "reason": a.reason,
    }


def wallet_record_out(r: WalletRecord) -> dict:
    return {
        "id": r.id,
        "type": r.type,
        "title": r.title,
        "amount": r.amount,
        "time": r.created_at,
        "orderId": r.order_id,
        "status": r.status,
    }


def wallet_out(db: Session, w: Wallet) -> dict:
    records = (
        db.query(WalletRecord)
        .filter(WalletRecord.guide_id == w.guide_id)
        .order_by(WalletRecord.created_at.desc())
        .all()
    )
    return {
        "balance": w.balance,
        "frozen": w.frozen,
        "totalIncome": w.total_income,
        "withdrawMin": w.withdraw_min,
        "records": [wallet_record_out(r) for r in records],
    }


def withdrawal_out(w: Withdrawal) -> dict:
    return {
        "id": w.id,
        "guideId": w.guide_id,
        "guideName": w.guide_name,
        "avatar": w.avatar,
        "amount": w.amount,
        "account": w.account,
        "accountNo": w.account_no,
        "appliedAt": w.applied_at,
        "status": w.status,
        "handledAt": w.handled_at,
        "reason": w.reason,
    }


def transaction_out(t: Transaction) -> dict:
    return {
        "id": t.id,
        "type": t.type,
        "title": t.title,
        "amount": t.amount,
        "orderId": t.order_id,
        "time": t.time,
        "balance": t.balance,
    }


def notification_out(n: Notification) -> dict:
    return {
        "id": n.id,
        "type": n.type,
        "audience": n.audience,
        "title": n.title,
        "desc": n.description,
        "time": n.time,
        "read": n.read,
        "link": n.link,
    }


def settings_out(s: Setting) -> dict:
    return {
        "platformName": s.platform_name,
        "slogan": s.slogan,
        "servicePhone": s.service_phone,
        "serviceEmail": s.service_email,
        "commissionRate": s.commission_rate,
        "withdrawMin": s.withdraw_min,
        "withdrawCycle": s.withdraw_cycle,
        "autoCancelMinutes": s.auto_cancel_minutes,
        "reviewSlaHours": s.review_sla_hours,
        "notifyAudit": s.notify_audit,
        "notifyWithdraw": s.notify_withdraw,
        "notifyReport": s.notify_report,
        "notifyWeekly": s.notify_weekly,
    }


def audit_log_out(a: AuditLog) -> dict:
    return {
        "id": a.id,
        "action": a.action,
        "target": a.target,
        "detail": a.detail,
        "operator": a.operator,
        "time": a.created_at,
    }
