import asyncio
import sys

from app.services.llm_service import (
    LLMConfigurationError,
    LLMProviderError,
    _generate_gemini_text,
)


def main() -> int:
    try:
        asyncio.run(
            _generate_gemini_text(
                "Reply with OK only.",
                "Confirm that the Gemini API connection is working.",
            )
        )
    except (LLMConfigurationError, LLMProviderError) as exc:
        print(f"Gemini connection check failed: {exc}", file=sys.stderr)
        return 1

    print("Gemini API connection successful.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
