import re


def detect_language(code: str, hint: str | None = None) -> str:
    if hint and hint.strip():
        return hint.strip().lower()

    stripped = code.lstrip()
    if re.search(r"\b(public\s+)?(class|interface)\s+\w+", code) and "System.out" in code:
        return "java"
    if re.search(r"\b(def|import|from)\b", code) or re.search(r"^\s*#", stripped):
        return "python"
    if re.search(r"\b(const|let|var|function|console\.log|=>)\b", code):
        return "javascript"
    if re.search(r"#include|std::|int\s+main", code):
        return "cpp"
    if re.search(r"\bpackage\s+[\w.]+", code) and "func " in code:
        return "go"
    if re.search(r"<html|<!DOCTYPE", code, re.I):
        return "html"
    if re.search(r"\bSELECT\b.*\bFROM\b", code, re.I):
        return "sql"
    return "text"

