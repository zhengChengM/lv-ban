"""时间等通用工具。"""
from datetime import datetime, timedelta


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def today_text() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def parse_time(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M")


def parse_date(text: str) -> datetime:
    return datetime.strptime(text[:10], "%Y-%m-%d")


def days_ago_text(days: int, hour: int = 10, minute: int = 0) -> str:
    target = datetime.now() - timedelta(days=days)
    return target.replace(hour=hour, minute=minute, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M")


def date_text(days_offset: int = 0) -> str:
    return (datetime.now() + timedelta(days=days_offset)).strftime("%Y-%m-%d")


def money(value: float) -> float:
    return round(float(value) + 1e-9, 2)
