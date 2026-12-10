import asyncio
from types import SimpleNamespace

from app.services import llm_service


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
    assert captured["async_closed"] is True
    assert captured["sync_closed"] is True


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
