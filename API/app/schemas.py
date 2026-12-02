"""请求体模型（字段沿用前端 camelCase，便于直接对接）。"""
from typing import Any

from pydantic import BaseModel, Field


class SmsCodeIn(BaseModel):
    phone: str


class LoginIn(BaseModel):
    phone: str
    code: str


class ProfileIn(BaseModel):
    nickname: str | None = None
    gender: str | None = None
    avatar: str | None = None
    bio: str | None = None
    city: str | None = None


class GuideApplyIn(BaseModel):
    name: str
    phone: str
    city: str
    years: int = 0
    tags: list[str] = Field(default_factory=list)
    intro: str = ""
    experience: str = ""
    avatar: str = ""
    docs: list[Any] = Field(default_factory=list)


class PostIn(BaseModel):
    content: str
    images: list[str] = Field(default_factory=list)
    location: str = ""
    goodsId: str = ""
    city: str = ""


class CommentIn(BaseModel):
    content: str
    parentId: str | None = None
    replyTo: str = ""


class OrderIn(BaseModel):
    goodsId: str
    date: str
    people: int = 1
    note: str = ""
    address: str = ""
    couponId: str = ""


class ReviewIn(BaseModel):
    rating: int = 5
    content: str = ""
    images: list[str] = []


class FeedbackIn(BaseModel):
    content: str
    contact: str = ""


class ReplyIn(BaseModel):
    content: str


class WithdrawIn(BaseModel):
    amount: float
    account: str = "支付宝"
    accountNo: str = ""


class GoodsIn(BaseModel):
    title: str
    type: str = "城市漫步"
    price: float
    unit: str = "/ 人"
    duration: str = ""
    city: str = ""
    region: list[str] = Field(default_factory=list)
    cover: str = ""
    images: list[str] = Field(default_factory=list)
    description: str = ""
    includes: list[str] = Field(default_factory=list)
    excludes: list[str] = Field(default_factory=list)
    rules: list[str] = Field(default_factory=list)
    notice: str = ""
    serviceArea: str = ""


class StatusIn(BaseModel):
    status: str
    reason: str = ""


class ReasonIn(BaseModel):
    reason: str = ""


class CityIn(BaseModel):
    name: str
    pinyin: str = ""
    hot: bool = False


class SettingsIn(BaseModel):
    platformName: str | None = None
    slogan: str | None = None
    servicePhone: str | None = None
    serviceEmail: str | None = None
    commissionRate: float | None = None
    withdrawMin: float | None = None
    withdrawCycle: str | None = None
    autoCancelMinutes: int | None = None
    reviewSlaHours: int | None = None
    notifyAudit: bool | None = None
    notifyWithdraw: bool | None = None
    notifyReport: bool | None = None
    notifyWeekly: bool | None = None


class ScheduleIn(BaseModel):
    date: str
    status: str = "open"
    note: str = ""


class RescheduleIn(BaseModel):
    date: str


class AccountIn(BaseModel):
    phone: str
    name: str = ""
    roleKey: str = "operator"


class RoleIn(BaseModel):
    roleKey: str


class CouponIn(BaseModel):
    name: str
    type: str = "fixed"
    value: float
    minAmount: float = 0
    total: int = 100
    perUserLimit: int = 1
    startAt: str = ""
    endAt: str = ""
    description: str = ""
