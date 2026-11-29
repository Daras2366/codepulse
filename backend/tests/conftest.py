"""Shared pytest fixtures for the backend test suite.

Provides an autouse fixture that resets the in-process AI Coach caches and
rate limiter before every test so module-level singletons cannot leak state
between tests (each test file uses its own in-memory database, so user ids
can collide across files).
"""

import pytest


@pytest.fixture(autouse=True)
def _reset_coach_singletons(monkeypatch):
    from app.core.rate_limit import rate_limiter
    from app.core.config import settings
    from app.services import coach_cache

    # Most unit tests mock Gemini responses; they should not share a tiny
    # production budget or depend on a real model identifier.
    monkeypatch.setattr(settings, "GEMINI_REQUESTS_PER_MINUTE", 0)
    monkeypatch.setattr(settings, "GEMINI_REQUESTS_PER_DAY", 0)
    if not settings.GEMINI_MODEL:
        monkeypatch.setattr(settings, "GEMINI_MODEL", "test-model")

    coach_cache.clear()
    rate_limiter.reset()
    yield
    coach_cache.clear()
    rate_limiter.reset()
