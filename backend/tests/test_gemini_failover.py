"""Mocked provider failures; these tests never call Google."""
import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from google.genai.errors import ClientError, ServerError

from app.core.config import settings
from app.services import gemini_service


def _service(monkeypatch, effects):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "fake-key")
    monkeypatch.setattr(settings, "GEMINI_MODEL", "primary")
    monkeypatch.setattr(settings, "GEMINI_FALLBACK_MODEL", "fallback")
    monkeypatch.setattr(settings, "GEMINI_MAX_RETRIES", 0)
    client = MagicMock()
    client.interactions.create.side_effect = effects
    monkeypatch.setattr(gemini_service.genai, "Client", lambda **kwargs: client)
    return gemini_service.GeminiService(), client


def _run(service):
    return asyncio.run(service.generate_coach_response("hello", "stats", "recommendations"))


def test_primary_success_uses_one_request(monkeypatch):
    service, client = _service(monkeypatch, [SimpleNamespace(output_text="ok")])
    assert _run(service) == "ok"
    assert client.interactions.create.call_count == 1


@pytest.mark.parametrize("first", [
    ClientError(404, {"error": {"message": "model not found"}}),
    ServerError(503, {"error": {"message": "unavailable"}}),
])
def test_model_failure_uses_fallback_once(monkeypatch, first):
    service, client = _service(monkeypatch, [first, SimpleNamespace(output_text="fallback ok")])
    assert _run(service) == "fallback ok"
    assert client.interactions.create.call_count == 2
    assert service.last_model == "fallback"


def test_daily_quota_does_not_retry_or_fallback(monkeypatch):
    error = ClientError(429, {"error": {"message": "requests per day exceeded", "status": "RESOURCE_EXHAUSTED"}})
    service, client = _service(monkeypatch, [error])
    with pytest.raises(gemini_service.GeminiProviderError) as result:
        _run(service)
    assert result.value.kind == gemini_service.KIND_DAILY_QUOTA
    assert client.interactions.create.call_count == 1


def test_both_models_fail_without_looping(monkeypatch):
    error = ServerError(503, {"error": {"message": "unavailable"}})
    service, client = _service(monkeypatch, [error, error])
    with pytest.raises(gemini_service.GeminiProviderError):
        _run(service)
    assert client.interactions.create.call_count == 2
