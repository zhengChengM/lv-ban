"""后台定时任务：超时未支付订单自动取消。"""
import asyncio
import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Order, Setting
from app.services import add_timeline, push_notification, release_coupon

logger = logging.getLogger("lvban.jobs")

CHECK_INTERVAL_SECONDS = 60


def cancel_expired_orders(db: Session) -> int:
    """把超过 auto_cancel_minutes 仍未支付的订单置为已取消，并通知用户。"""
    setting = db.get(Setting, 1)
    minutes = setting.auto_cancel_minutes if setting else 30
    if not minutes or minutes <= 0:
        return 0

    deadline = (datetime.now() - timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M")
    rows = db.query(Order).filter(Order.status == 0, Order.created_at < deadline).all()
    if not rows:
        return 0

    for order in rows:
        order.status = 5
        release_coupon(db, order)
        add_timeline(db, order.id, "超时未支付，系统取消", "系统")
        push_notification(
            db,
            "user",
            "order",
            "订单已自动取消",
            f"{order.title} · 超过 {minutes} 分钟未支付",
            f"/pages/order/detail?id={order.id}",
            order.user_id,
        )
    db.commit()
    return len(rows)


async def auto_cancel_loop() -> None:
    while True:
        try:
            await asyncio.sleep(CHECK_INTERVAL_SECONDS)
            with SessionLocal() as db:
                count = cancel_expired_orders(db)
                if count:
                    logger.info("自动取消超时订单 %s 笔", count)
        except asyncio.CancelledError:
            break
        except Exception:
            logger.exception("自动取消任务执行异常")
