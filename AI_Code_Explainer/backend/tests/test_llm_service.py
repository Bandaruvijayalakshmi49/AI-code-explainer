import asyncio
from types import SimpleNamespace

import pytest

from app.services import llm_service


@pytest.fixture(autouse=True)
def clear_llm_caches():
    llm_service._TEXT_CACHE.clear()
    llm_service._TEXT_IN_FLIGHT.clear()
    llm_service.get_gemini_client.cache_clear()
    llm_service.get_openai_llm.cache_clear()
    yield
    llm_service._TEXT_CACHE.clear()
    llm_service._TEXT_IN_FLIGHT.clear()
    llm_service.get_gemini_client.cache_clear()
    llm_service.get_openai_llm.cache_clear()


def test_gemini_text_generation_uses_async_client(monkeypatch):
    captured = {}

    class FakeModels:
        async def generate_content(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(text="Grounded response")

    class FakeAsyncClient:
        models = FakeModels()

        async def aclose(self):
            captured["async_closed"] = True

    class FakeClient:
        aio = FakeAsyncClient()

        def close(self):
            captured["sync_closed"] = True

    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key="test-key",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)
    monkeypatch.setattr(
        llm_service.genai,
        "Client",
        lambda **kwargs: FakeClient(),
    )

    result = asyncio.run(llm_service.generate_text("system prompt", "user prompt"))

    assert result == "Grounded response"
    assert captured["contents"] == "user prompt"
    assert captured["config"].system_instruction == "system prompt"


def test_gemini_falls_back_when_primary_is_unavailable(monkeypatch):
    models_tried = []

    class FakeModels:
        async def generate_content(self, **kwargs):
            models_tried.append(kwargs["model"])
            if len(models_tried) == 1:
                raise llm_service.APIError(
                    503,
                    {"error": {"code": 503, "message": "Busy", "status": "UNAVAILABLE"}},
                )
            return SimpleNamespace(text="Fallback response")

    class FakeAsyncClient:
        models = FakeModels()

        async def aclose(self):
            return None

    class FakeClient:
        aio = FakeAsyncClient()

        def close(self):
            return None

    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key="test-key",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)
    monkeypatch.setattr(
        llm_service.genai,
        "Client",
        lambda **kwargs: FakeClient(),
    )

    result = asyncio.run(llm_service.generate_text("system", "question"))

    assert result == "Fallback response"
    assert models_tried == ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


def test_gemini_key_with_aq_prefix_is_passed_to_sdk(monkeypatch):
    captured = {}

    class FakeModels:
        async def generate_content(self, **kwargs):
            return SimpleNamespace(text="Accepted by the mocked API")

    class FakeAsyncClient:
        models = FakeModels()

        async def aclose(self):
            return None

    class FakeClient:
        aio = FakeAsyncClient()

        def close(self):
            return None

    def fake_client(**kwargs):
        captured.update(kwargs)
        return FakeClient()

    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key="AQ.test-api-key",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)
    monkeypatch.setattr(llm_service.genai, "Client", fake_client)

    result = asyncio.run(
        llm_service.generate_text("AQ prefix system", "AQ prefix user")
    )

    assert result == "Accepted by the mocked API"
    assert captured["api_key"] == "AQ.test-api-key"


def test_gemini_missing_key_fails_before_client_creation(monkeypatch):
    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key=" ",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)

    try:
        asyncio.run(llm_service.generate_text("missing key system", "missing key user"))
    except llm_service.LLMConfigurationError as exc:
        assert "GEMINI_API_KEY is missing" in str(exc)
    else:
        raise AssertionError("Expected a missing-key configuration error")


def test_gemini_unauthenticated_error_is_actionable_and_sanitized(monkeypatch):
    class FakeModels:
        async def generate_content(self, **kwargs):
            raise llm_service.APIError(
                401,
                {
                    "error": {
                        "code": 401,
                        "message": "ACCESS_TOKEN_TYPE_UNSUPPORTED: credential-redacted",
                        "status": "UNAUTHENTICATED",
                    }
                },
            )

    class FakeAsyncClient:
        models = FakeModels()

        async def aclose(self):
            return None

    class FakeClient:
        aio = FakeAsyncClient()

        def close(self):
            return None

    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key="test-key",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)
    monkeypatch.setattr(llm_service.genai, "Client", lambda **kwargs: FakeClient())

    try:
        asyncio.run(
            llm_service.generate_text(
                "authentication error test system",
                "authentication error test question",
            )
        )
    except llm_service.LLMConfigurationError as exc:
        assert "Google rejected GEMINI_API_KEY" in str(exc)
        assert "OAuth/Bearer access token" in str(exc)
        assert "credential-redacted" not in str(exc)
    else:
        raise AssertionError("Expected an authentication configuration error")


def test_gemini_invalid_key_response_is_configuration_error(monkeypatch):
    class FakeModels:
        async def generate_content(self, **kwargs):
            raise llm_service.APIError(
                400,
                {
                    "error": {
                        "code": 400,
                        "message": "API key not valid. Please pass a valid API key.",
                        "status": "INVALID_ARGUMENT",
                    }
                },
            )

    class FakeAsyncClient:
        models = FakeModels()

        async def aclose(self):
            return None

    class FakeClient:
        aio = FakeAsyncClient()

        def close(self):
            return None

    settings = SimpleNamespace(
        llm_provider="gemini",
        gemini_api_key="test-key",
        gemini_model="gemini-3.8-flash",
        gemini_fallback_model="gemini-3.5-flash-lite",
    )
    monkeypatch.setattr(llm_service, "get_settings", lambda: settings)
    monkeypatch.setattr(llm_service.genai, "Client", lambda **kwargs: FakeClient())

    try:
        asyncio.run(
            llm_service.generate_text(
                "invalid API key test system",
                "invalid API key test user",
            )
        )
    except llm_service.LLMConfigurationError as exc:
        assert "Google rejected GEMINI_API_KEY" in str(exc)
        assert "API key not valid" not in str(exc)
    else:
        raise AssertionError("Expected an invalid-key configuration error")
