"""Provider attempt accounting uses no live Gemini calls."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.models.gemini_state import GeminiQuota
from app.models.base import Base
from app.services.gemini_quota import GeminiQuotaExceeded, reserve_attempt
from app.services import gemini_quota


def test_minute_limit_is_atomic_and_rejects_extra_attempt(monkeypatch):
    db_engine = create_engine("sqlite://", poolclass=StaticPool,
                              connect_args={"check_same_thread": False})
    GeminiQuota.__table__.create(db_engine)
    monkeypatch.setattr(gemini_quota.settings, "GEMINI_REQUESTS_PER_MINUTE", 2)
    monkeypatch.setattr(gemini_quota.settings, "GEMINI_REQUESTS_PER_DAY", 10)
    reserve_attempt(db_engine)
    reserve_attempt(db_engine)
    with pytest.raises(GeminiQuotaExceeded) as error:
        reserve_attempt(db_engine)
    assert error.value.daily is False


def test_daily_limit_does_not_consume_minute_on_rejection(monkeypatch):
    db_engine = create_engine("sqlite://", poolclass=StaticPool,
                              connect_args={"check_same_thread": False})
    GeminiQuota.__table__.create(db_engine)
    monkeypatch.setattr(gemini_quota.settings, "GEMINI_REQUESTS_PER_MINUTE", 10)
    monkeypatch.setattr(gemini_quota.settings, "GEMINI_REQUESTS_PER_DAY", 1)
    reserve_attempt(db_engine)
    with pytest.raises(GeminiQuotaExceeded) as error:
        reserve_attempt(db_engine)
    assert error.value.daily is True
    with db_engine.connect() as connection:
        from sqlalchemy import select
        minute = connection.execute(select(GeminiQuota.attempts).where(GeminiQuota.scope == "minute")).scalar_one()
    assert minute == 1
