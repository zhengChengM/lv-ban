"""极简内存限流：按 key 统计滑动窗口内的请求次数。

单进程实现，适用于开发与单实例部署；多实例部署时应换成 Redis 版本。
"""
import time
from collections import defaultdict, deque

from app.core.response import ApiError

_buckets: dict[str, deque] = defaultdict(deque)


def check(key: str, limit: int = 5, window: int = 60) -> None:
    """在 window 秒内超过 limit 次则抛出 429。"""
    now = time.time()
    bucket = _buckets[key]
    while bucket and now - bucket[0] > window:
        bucket.popleft()
    if len(bucket) >= limit:
        raise ApiError("操作过于频繁，请稍后再试", code=429, status_code=429)
    bucket.append(now)


def reset() -> None:
    """清空计数，供测试使用。"""
    _buckets.clear()
