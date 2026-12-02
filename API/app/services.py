"""跨模块复用的小逻辑：订单号、进度节点、分佣结算、操作留痕。"""
import random

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import (
    AuditLog,
    Guide,
    Notification,
    Order,
    OrderTimeline,
    Transaction,
    User,
    UserCoupon,
    Wallet,
    WalletRecord,
)
from app.utils import money, now_text


def gen_order_no(db: Session) -> str:
    while True:
        candidate = f"LB{now_text()[:10].replace('-', '')}{random.randint(1000, 9999)}"
        if not db.get(Order, candidate):
            return candidate


def gen_id(prefix: str) -> str:
    return f"{prefix}{now_text()[:10].replace('-', '')}{random.randint(100000, 999999)}"


def add_timeline(db: Session, order_id: str, label: str, operator: str) -> None:
    db.add(OrderTimeline(order_id=order_id, label=label, operator=operator, time=now_text()))


def consume_coupon(db: Session, order: Order) -> None:
    """支付成功后核销订单使用的优惠券。"""
    if not order.coupon_id:
        return
    coupon = db.get(UserCoupon, order.coupon_id)
    if coupon and coupon.status in ("unused", "locked"):
        coupon.status = "used"
        coupon.used_at = now_text()
        coupon.order_id = order.id


def release_coupon(db: Session, order: Order) -> None:
    """订单取消后返还预占/已核销的优惠券。"""
    if not order.coupon_id:
        return
    coupon = db.get(UserCoupon, order.coupon_id)
    if coupon and coupon.status in ("locked", "used"):
        coupon.status = "unused"
        coupon.used_at = ""
        coupon.order_id = ""


def settle_order(db: Session, order: Order, user: User) -> None:
    """订单完成后结算：地陪钱包入账 + 平台抽佣流水。"""
    goods_share = money(order.amount * (100 - settings.commission_rate) / 100)
    platform_share = money(order.amount * settings.commission_rate / 100)

    guide = db.get(Guide, order.guide_id)
    if guide:
        guide.orders += 1
        guide.income = money(guide.income + goods_share)

    wallet = db.get(Wallet, order.guide_id)
    if not wallet:
        wallet = Wallet(guide_id=order.guide_id, balance=0, frozen=0, total_income=0, withdraw_min=50)
        db.add(wallet)
        db.flush()
    wallet.balance = money(wallet.balance + goods_share)
    wallet.total_income = money(wallet.total_income + goods_share)

    db.add(
        WalletRecord(
            id=gen_id("w"),
            guide_id=order.guide_id,
            type="income",
            title=f"订单分佣 · {order.title}",
            amount=goods_share,
            order_id=order.id,
            status="已到账",
            created_at=now_text(),
        )
    )

    last_balance = db.query(Transaction).order_by(Transaction.time.desc()).first()
    balance = money((last_balance.balance if last_balance else 0) + platform_share)
    db.add(
        Transaction(
            id=gen_id("TX"),
            type="income",
            title=f"订单分佣 · {order.title}",
            amount=platform_share,
            order_id=order.id,
            time=now_text(),
            balance=balance,
        )
    )

    user.order_count += 1
    user.spent = money(user.spent + order.amount)


def push_notification(
    db: Session,
    audience: str,
    notify_type: str,
    title: str,
    description: str = "",
    link: str = "",
    user_id: str | None = None,
) -> None:
    """写入一条通知。audience=user 投递给指定用户，audience=admin 投递给运营中台。"""
    db.add(
        Notification(
            id=gen_id("n_"),
            type=notify_type,
            audience=audience,
            user_id=user_id,
            title=title,
            description=description,
            time=now_text(),
            read=False,
            link=link,
        )
    )


def log_action(db: Session, action: str, target: str, detail: str, operator: str) -> None:
    db.add(
        AuditLog(
            id=gen_id("log"),
            action=action,
            target=target,
            detail=detail,
            operator=operator,
            created_at=now_text(),
        )
    )
