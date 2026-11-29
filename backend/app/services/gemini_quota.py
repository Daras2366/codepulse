"""Atomic, persistent budget for every outbound Gemini attempt."""

from datetime import datetime, timezone

from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine


class GeminiQuotaExceeded(RuntimeError):
    def __init__(self, daily: bool, retry_after: int):
        self.daily = daily
        self.retry_after = retry_after
        super().__init__("Daily Gemini budget exhausted" if daily else "Gemini minute budget exhausted")


def reserve_attempt(bind=None) -> None:
    """Reserve both budgets in one transaction before a provider request.

    The conditional UPSERT serializes concurrent workers on each bucket. A
    rejected daily reservation rolls back the minute reservation as well.
    """
    now = datetime.now(timezone.utc)
    epoch = int(now.timestamp())
    buckets = (
        ("minute", str(epoch // 60), settings.GEMINI_REQUESTS_PER_MINUTE, 60 - epoch % 60),
        ("day", now.strftime("%Y-%m-%d"), settings.GEMINI_REQUESTS_PER_DAY,
         86400 - (now.hour * 3600 + now.minute * 60 + now.second)),
    )
    with (bind or engine).begin() as connection:
        for scope, bucket, limit, retry_after in buckets:
            if limit <= 0:
                continue
            result = connection.execute(text("""
                INSERT INTO gemini_quota (scope, bucket, attempts)
                VALUES (:scope, :bucket, 1)
                ON CONFLICT (scope, bucket) DO UPDATE
                SET attempts = gemini_quota.attempts + 1
                WHERE gemini_quota.attempts < :limit
            """), {"scope": scope, "bucket": bucket, "limit": limit})
            if result.rowcount == 0:
                raise GeminiQuotaExceeded(scope == "day", retry_after)
