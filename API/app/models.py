"""数据模型：19 张表，覆盖 C 端与运营中台。"""
from typing import Any

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class User(Base):
    """平台用户（游客 / 地陪账号）"""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    avatar: Mapped[str] = mapped_column(String(255), default="")
    gender: Mapped[str] = mapped_column(String(8), default="保密")
    role: Mapped[str] = mapped_column(String(16), default="tourist")
    city: Mapped[str] = mapped_column(String(32), default="成都")
    level: Mapped[str] = mapped_column(String(32), default="新用户")
    status: Mapped[str] = mapped_column(String(16), default="normal")
    bio: Mapped[str] = mapped_column(String(255), default="")
    badge: Mapped[str] = mapped_column(String(32), default="")
    guide_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    registered_at: Mapped[str] = mapped_column(String(32), default="")
    last_active: Mapped[str] = mapped_column(String(32), default="")
    order_count: Mapped[int] = mapped_column(Integer, default=0)
    spent: Mapped[float] = mapped_column(Float, default=0)


class Admin(Base):
    """运营中台管理员"""

    __tablename__ = "admins"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    role: Mapped[str] = mapped_column(String(32), default="ops")
    role_key: Mapped[str] = mapped_column(String(16), default="operator", index=True)
    avatar: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(16), default="normal")
    created_at: Mapped[str] = mapped_column(String(32), default="")


class Guide(Base):
    """地陪"""

    __tablename__ = "guides"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    avatar: Mapped[str] = mapped_column(String(255), default="")
    city: Mapped[str] = mapped_column(String(32), default="")
    phone: Mapped[str] = mapped_column(String(20), default="")
    rating: Mapped[float] = mapped_column(Float, default=5)
    reviews: Mapped[int] = mapped_column(Integer, default=0)
    years: Mapped[int] = mapped_column(Integer, default=0)
    orders: Mapped[int] = mapped_column(Integer, default=0)
    income: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[str] = mapped_column(String(16), default="active")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    tags: Mapped[Any] = mapped_column(JSON, default=list)
    slogan: Mapped[str] = mapped_column(String(255), default="")
    joined_at: Mapped[str] = mapped_column(String(32), default="")
    service_count: Mapped[int] = mapped_column(Integer, default=0)


class GuideApplication(Base):
    """地陪入驻申请"""

    __tablename__ = "guide_applications"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    avatar: Mapped[str] = mapped_column(String(255), default="")
    phone: Mapped[str] = mapped_column(String(20), default="")
    city: Mapped[str] = mapped_column(String(32), default="")
    years: Mapped[int] = mapped_column(Integer, default=0)
    tags: Mapped[Any] = mapped_column(JSON, default=list)
    intro: Mapped[str] = mapped_column(Text, default="")
    experience: Mapped[str] = mapped_column(Text, default="")
    docs: Mapped[Any] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(16), default="pending")
    submitted_at: Mapped[str] = mapped_column(String(32), default="")
    reviewer: Mapped[str] = mapped_column(String(64), default="")
    reviewed_at: Mapped[str] = mapped_column(String(32), default="")
    reason: Mapped[str] = mapped_column(Text, default="")


class City(Base):
    """开通城市"""

    __tablename__ = "cities"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    letter: Mapped[str] = mapped_column(String(2), default="")
    pinyin: Mapped[str] = mapped_column(String(64), default="")
    hot: Mapped[bool] = mapped_column(Boolean, default=False)
    online: Mapped[bool] = mapped_column(Boolean, default=True)
    sort: Mapped[int] = mapped_column(Integer, default=0)
    goods_count: Mapped[int] = mapped_column(Integer, default=0)
    guide_count: Mapped[int] = mapped_column(Integer, default=0)
    gmv: Mapped[float] = mapped_column(Float, default=0)


class Goods(Base):
    """服务商品"""

    __tablename__ = "goods"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    guide_id: Mapped[str] = mapped_column(String(32), index=True)
    guide_name: Mapped[str] = mapped_column(String(64), default="")
    title: Mapped[str] = mapped_column(String(128), default="")
    type: Mapped[str] = mapped_column(String(32), default="城市漫步")
    price: Mapped[float] = mapped_column(Float, default=0)
    unit: Mapped[str] = mapped_column(String(16), default="")
    duration: Mapped[str] = mapped_column(String(32), default="")
    city: Mapped[str] = mapped_column(String(32), index=True)
    region: Mapped[Any] = mapped_column(JSON, default=list)
    cover: Mapped[str] = mapped_column(String(255), default="")
    images: Mapped[Any] = mapped_column(JSON, default=list)
    tags: Mapped[Any] = mapped_column(JSON, default=list)
    sold: Mapped[int] = mapped_column(Integer, default=0)
    rating: Mapped[float] = mapped_column(Float, default=5)
    reviews_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(16), default="online")
    recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    description: Mapped[str] = mapped_column("desc", Text, default="")
    includes: Mapped[Any] = mapped_column(JSON, default=list)
    excludes: Mapped[Any] = mapped_column(JSON, default=list)
    rules: Mapped[Any] = mapped_column(JSON, default=list)
    notice: Mapped[str] = mapped_column(Text, default="")
    service_area: Mapped[str] = mapped_column(String(128), default="")
    distance: Mapped[str] = mapped_column(String(16), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")
    force_reason: Mapped[str] = mapped_column(Text, default="")


class GoodsReview(Base):
    """商品评价"""

    __tablename__ = "goods_reviews"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    goods_id: Mapped[str] = mapped_column(String(32), index=True)
    order_id: Mapped[str] = mapped_column(String(32), default="")
    user_id: Mapped[str] = mapped_column(String(32), default="")
    name: Mapped[str] = mapped_column(String(64), default="")
    avatar: Mapped[str] = mapped_column(String(255), default="")
    rating: Mapped[int] = mapped_column(Integer, default=5)
    content: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[Any] = mapped_column(JSON, default=list)
    images: Mapped[Any | None] = mapped_column(JSON, nullable=True, default=list)
    reply: Mapped[str] = mapped_column(String(500), default="")
    replied_at: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(16), default="visible", index=True)
    created_at: Mapped[str] = mapped_column(String(32), default="")


class Favorite(Base):
    """用户收藏的服务"""

    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "goods_id", name="uq_favorite_user_goods"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    goods_id: Mapped[str] = mapped_column(String(32), index=True)
    created_at: Mapped[str] = mapped_column(String(32), default="")


class CouponTemplate(Base):
    """优惠券模板"""

    __tablename__ = "coupon_templates"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    type: Mapped[str] = mapped_column(String(16), default="fixed")
    value: Mapped[float] = mapped_column(Float, default=0)
    min_amount: Mapped[float] = mapped_column(Float, default=0)
    total: Mapped[int] = mapped_column(Integer, default=0)
    claimed: Mapped[int] = mapped_column(Integer, default=0)
    per_user_limit: Mapped[int] = mapped_column(Integer, default=1)
    start_at: Mapped[str] = mapped_column(String(32), default="")
    end_at: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(16), default="active", index=True)
    description: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")


class UserCoupon(Base):
    """用户领取的优惠券"""

    __tablename__ = "user_coupons"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    template_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    status: Mapped[str] = mapped_column(String(16), default="unused", index=True)
    received_at: Mapped[str] = mapped_column(String(32), default="")
    used_at: Mapped[str] = mapped_column(String(32), default="")
    order_id: Mapped[str] = mapped_column(String(32), default="")


class Post(Base):
    """社区动态"""

    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), default="")
    city: Mapped[str] = mapped_column(String(32), index=True)
    author_name: Mapped[str] = mapped_column(String(64), default="")
    author_avatar: Mapped[str] = mapped_column(String(255), default="")
    author_role: Mapped[str] = mapped_column(String(16), default="游客")
    author_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    content: Mapped[str] = mapped_column(Text, default="")
    images: Mapped[Any] = mapped_column(JSON, default=list)
    location: Mapped[str] = mapped_column(String(128), default="")
    goods_id: Mapped[str] = mapped_column(String(32), default="")
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(16), default="published")
    reports: Mapped[int] = mapped_column(Integer, default=0)
    report_reason: Mapped[str] = mapped_column(Text, default="")
    recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[str] = mapped_column(String(32), default="")


class PostLike(Base):
    """动态点赞"""

    __tablename__ = "post_likes"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_post_like"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    post_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)


class Comment(Base):
    """动态评论与回复"""

    __tablename__ = "comments"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    post_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = mapped_column(String(32), default="")
    parent_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    reply_to: Mapped[str] = mapped_column(String(64), default="")
    user_name: Mapped[str] = mapped_column(String(64), default="")
    user_avatar: Mapped[str] = mapped_column(String(255), default="")
    content: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")


class Order(Base):
    """订单"""

    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    goods_id: Mapped[str] = mapped_column(String(32), index=True)
    guide_id: Mapped[str] = mapped_column(String(32), index=True)
    guide_name: Mapped[str] = mapped_column(String(64), default="")
    guide_avatar: Mapped[str] = mapped_column(String(255), default="")
    guide_phone: Mapped[str] = mapped_column(String(20), default="")
    tourist_name: Mapped[str] = mapped_column(String(64), default="")
    tourist_avatar: Mapped[str] = mapped_column(String(255), default="")
    tourist_phone: Mapped[str] = mapped_column(String(20), default="")
    title: Mapped[str] = mapped_column(String(128), default="")
    cover: Mapped[str] = mapped_column(String(255), default="")
    type: Mapped[str] = mapped_column(String(32), default="")
    city: Mapped[str] = mapped_column(String(32), index=True)
    unit: Mapped[str] = mapped_column(String(16), default="")
    amount: Mapped[float] = mapped_column(Float, default=0)
    discount: Mapped[float] = mapped_column(Float, default=0)
    coupon_id: Mapped[str] = mapped_column(String(32), default="")
    people: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[int] = mapped_column(Integer, default=0, index=True)
    channel: Mapped[str] = mapped_column(String(32), default="微信支付")
    note: Mapped[str] = mapped_column(Text, default="")
    appoint_date: Mapped[str] = mapped_column(String(32), default="")
    address: Mapped[str] = mapped_column(String(255), default="")
    rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    review: Mapped[str] = mapped_column(Text, default="")
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)
    accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    accepted_at: Mapped[str] = mapped_column(String(32), default="")
    created_at: Mapped[str] = mapped_column(String(32), index=True, default="")


class OrderTimeline(Base):
    """订单进度节点"""

    __tablename__ = "order_timelines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(32), index=True)
    label: Mapped[str] = mapped_column(String(32), default="")
    operator: Mapped[str] = mapped_column(String(64), default="")
    time: Mapped[str] = mapped_column(String(32), default="")


class Payment(Base):
    """支付流水：一笔订单最多一条成功支付记录。"""

    __tablename__ = "payments"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    channel: Mapped[str] = mapped_column(String(32), default="微信支付")
    amount: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[str] = mapped_column(String(16), default="created", index=True)
    trade_no: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")
    paid_at: Mapped[str] = mapped_column(String(32), default="")


class Refund(Base):
    """退款单：取消已支付订单时生成。"""

    __tablename__ = "refunds"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(32), index=True)
    payment_id: Mapped[str] = mapped_column(String(32), default="")
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    amount: Mapped[float] = mapped_column(Float, default=0)
    reason: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(16), default="processing", index=True)
    trade_no: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")
    handled_at: Mapped[str] = mapped_column(String(32), default="")


class GuideSchedule(Base):
    """地陪档期：按天设置可服务 / 已约满 / 休息。"""

    __tablename__ = "guide_schedules"
    __table_args__ = (UniqueConstraint("guide_id", "date", name="uq_guide_schedule_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    guide_id: Mapped[str] = mapped_column(String(32), index=True)
    date: Mapped[str] = mapped_column(String(16), index=True)
    status: Mapped[str] = mapped_column(String(16), default="open")
    note: Mapped[str] = mapped_column(String(128), default="")


class Wallet(Base):
    """地陪钱包"""

    __tablename__ = "wallets"

    guide_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    balance: Mapped[float] = mapped_column(Float, default=0)
    frozen: Mapped[float] = mapped_column(Float, default=0)
    total_income: Mapped[float] = mapped_column(Float, default=0)
    withdraw_min: Mapped[float] = mapped_column(Float, default=50)


class WalletRecord(Base):
    """钱包收支明细"""

    __tablename__ = "wallet_records"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    guide_id: Mapped[str] = mapped_column(String(32), index=True)
    type: Mapped[str] = mapped_column(String(16), default="income")
    title: Mapped[str] = mapped_column(String(128), default="")
    amount: Mapped[float] = mapped_column(Float, default=0)
    order_id: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(32), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")


class Withdrawal(Base):
    """提现申请"""

    __tablename__ = "withdrawals"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    guide_id: Mapped[str] = mapped_column(String(32), index=True)
    guide_name: Mapped[str] = mapped_column(String(64), default="")
    avatar: Mapped[str] = mapped_column(String(255), default="")
    amount: Mapped[float] = mapped_column(Float, default=0)
    account: Mapped[str] = mapped_column(String(32), default="支付宝")
    account_no: Mapped[str] = mapped_column(String(64), default="")
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    applied_at: Mapped[str] = mapped_column(String(32), default="")
    handled_at: Mapped[str] = mapped_column(String(32), default="")
    reason: Mapped[str] = mapped_column(Text, default="")


class Transaction(Base):
    """平台资金流水"""

    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    type: Mapped[str] = mapped_column(String(16), default="income")
    title: Mapped[str] = mapped_column(String(128), default="")
    amount: Mapped[float] = mapped_column(Float, default=0)
    order_id: Mapped[str] = mapped_column(String(32), default="")
    time: Mapped[str] = mapped_column(String(32), default="")
    balance: Mapped[float] = mapped_column(Float, default=0)


class Notification(Base):
    """通知

    audience=admin 为运营侧通知（PC），audience=user 为用户侧通知（APP）。
    user_id 为空表示该受众下的广播通知。
    """

    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    type: Mapped[str] = mapped_column(String(16), default="audit")
    audience: Mapped[str] = mapped_column(String(16), default="admin", index=True)
    user_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(128), default="")
    description: Mapped[str] = mapped_column("desc", String(255), default="")
    time: Mapped[str] = mapped_column(String(32), default="")
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    link: Mapped[str] = mapped_column(String(128), default="")


class Setting(Base):
    """平台配置（单行）"""

    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    platform_name: Mapped[str] = mapped_column(String(64), default="旅伴")
    slogan: Mapped[str] = mapped_column(String(128), default="和本地人一起旅行")
    service_phone: Mapped[str] = mapped_column(String(32), default="")
    service_email: Mapped[str] = mapped_column(String(64), default="")
    commission_rate: Mapped[float] = mapped_column(Float, default=15)
    withdraw_min: Mapped[float] = mapped_column(Float, default=50)
    withdraw_cycle: Mapped[str] = mapped_column(String(16), default="T+1")
    auto_cancel_minutes: Mapped[int] = mapped_column(Integer, default=30)
    review_sla_hours: Mapped[int] = mapped_column(Integer, default=24)
    notify_audit: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_withdraw: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_report: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_weekly: Mapped[bool] = mapped_column(Boolean, default=False)


class Feedback(Base):
    """用户意见反馈 / 客服工单"""

    __tablename__ = "feedbacks"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    contact: Mapped[str] = mapped_column(String(64), default="")
    content: Mapped[str] = mapped_column(Text, default="")
    reply: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    created_at: Mapped[str] = mapped_column(String(32), default="")
    handled_at: Mapped[str] = mapped_column(String(32), default="")


class Footprint(Base):
    """用户浏览足迹（同一商品只保留最近一次）"""

    __tablename__ = "footprints"
    __table_args__ = (UniqueConstraint("user_id", "goods_id", name="uq_footprint_user_goods"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    goods_id: Mapped[str] = mapped_column(String(32), index=True)
    viewed_at: Mapped[str] = mapped_column(String(32), default="")


class AuditLog(Base):
    """运营操作留痕"""

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    action: Mapped[str] = mapped_column(String(64), default="")
    target: Mapped[str] = mapped_column(String(128), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    operator: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[str] = mapped_column(String(32), default="")
