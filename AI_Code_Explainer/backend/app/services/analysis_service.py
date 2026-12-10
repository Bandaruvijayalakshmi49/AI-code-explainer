from collections import OrderedDict
from hashlib import sha256

from app.services.llm_service import generate_text


_ANALYSIS_CACHE: OrderedDict[str, str] = OrderedDict()
_ANALYSIS_CACHE_LIMIT = 64


async def analyze_code(operation: str, code: str, language: str, depth: str = "beginner") -> str:
    instructions = {
        "explain": (
            f"Explain this {language} code for a {depth} audience. Include:\n"
            "1. Purpose and execution flow\n"
            "2. Line-by-line or grouped-code explanation\n"
            "3. Functions/classes/variables/loops/conditions\n"
            "4. Input and expected output examples\n"
            "5. Important lines"
        ),
        "debug": (
            f"Debug this {language} code. Identify syntax or likely logical issues, "
            "line references, why each issue happens, a corrected version, and possible improvements. "
            "Do not claim code was executed."
        ),
        "optimize": (
            f"Optimize this {language} code. Identify unnecessary operations, suggest efficient alternatives, "
            "estimate time and space complexity, provide optimized code, and compare it with the original."
        ),
        "documentation": (
            f"Generate useful documentation for this {language} code. Include docstrings, parameter and return "
            "documentation, class/function summaries, a README section, and a project overview."
        ),
    }
    system = (
        "You are a senior software engineer and patient programming instructor. "
        "Ground every claim in the submitted source. Use Markdown with clear headings. "
        "Never invent results or claim code was executed."
    )
    user = f"{instructions[operation]}\n\n```{language}\n{code}\n```"

    cache_key = sha256(
        f"{operation}\0{language}\0{depth}\0{code}".encode("utf-8")
    ).hexdigest()
    cached = _ANALYSIS_CACHE.get(cache_key)
    if cached is not None:
        _ANALYSIS_CACHE.move_to_end(cache_key)
        return cached

    result = await generate_text(system, user)
    _ANALYSIS_CACHE[cache_key] = result
    _ANALYSIS_CACHE.move_to_end(cache_key)
    if len(_ANALYSIS_CACHE) > _ANALYSIS_CACHE_LIMIT:
        _ANALYSIS_CACHE.popitem(last=False)
    return result

