from collections import OrderedDict
from functools import lru_cache
from hashlib import sha256
from time import monotonic

from google import genai
from google.genai.errors import APIError
from google.genai.types import GenerateContentConfig
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import get_settings


class LLMConfigurationError(RuntimeError):
    pass


class LLMProviderError(RuntimeError):
    pass


_TEXT_CACHE: OrderedDict[str, tuple[float, str]] = OrderedDict()
_TEXT_CACHE_LIMIT = 128
_TEXT_CACHE_TTL_SECONDS = 15 * 60


@lru_cache
def get_openai_llm() -> BaseChatModel:
    settings = get_settings()
    if not settings.openai_api_key:
        raise LLMConfigurationError(
            "OPENAI_API_KEY is missing. Add it to the .env file and restart the backend."
        )
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.2,
        timeout=60,
        max_retries=1,
    )


async def _generate_gemini_text(system_prompt: str, user_prompt: str) -> str:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise LLMConfigurationError(
            "GEMINI_API_KEY is missing. Add it to the .env file and restart the backend."
        )

    models = [settings.gemini_model]
    fallback_model = settings.gemini_fallback_model
    if fallback_model and fallback_model not in models:
        models.append(fallback_model)

    for model in models:
        client = genai.Client(api_key=settings.gemini_api_key)
        try:
            response = await client.aio.models.generate_content(
                model=model,
                contents=user_prompt,
                config=GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.2,
                    max_output_tokens=4096,
                ),
            )
        except APIError as exc:
            if exc.code == 503 and model == models[0] and len(models) > 1:
                continue
            raise LLMProviderError(f"Gemini API request failed: {exc}") from exc
        finally:
            await client.aio.aclose()
            client.close()

        if not response.text:
            raise LLMProviderError(f"Gemini model '{model}' returned an empty response.")
        return response.text

    raise LLMProviderError("Gemini primary and fallback models returned no response.")


async def generate_text(system_prompt: str, user_prompt: str) -> str:
    settings = get_settings()
    provider = settings.llm_provider.lower()
    cache_key = sha256(
        f"{provider}\0{getattr(settings, 'gemini_model', '')}\0{getattr(settings, 'openai_model', '')}\0{system_prompt}\0{user_prompt}".encode("utf-8")
    ).hexdigest()
    now = monotonic()
    cached = _TEXT_CACHE.get(cache_key)
    if cached is not None:
        cached_at, result = cached
        if now - cached_at < _TEXT_CACHE_TTL_SECONDS:
            _TEXT_CACHE.move_to_end(cache_key)
            return result
        _TEXT_CACHE.pop(cache_key, None)

    if provider == "gemini":
        result = await _generate_gemini_text(system_prompt, user_prompt)
    elif provider == "openai":
        llm = get_openai_llm()
        response = await llm.ainvoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )
        result = str(response.content)
    else:
        raise LLMConfigurationError(
            "LLM_PROVIDER must be either 'gemini' or 'openai'."
        )

    _TEXT_CACHE[cache_key] = (now, result)
    _TEXT_CACHE.move_to_end(cache_key)
    if len(_TEXT_CACHE) > _TEXT_CACHE_LIMIT:
        _TEXT_CACHE.popitem(last=False)
    return result

