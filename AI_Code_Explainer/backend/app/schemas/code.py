from typing import Literal

from pydantic import BaseModel, Field


class CodeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)
    language: str | None = None
    depth: Literal["beginner", "intermediate", "advanced"] = "beginner"
    project_id: int | None = None


class DebugRequest(CodeRequest):
    pass


class OptimizeRequest(CodeRequest):
    pass


class DocumentationRequest(CodeRequest):
    documentation_type: Literal["docstrings", "readme", "project_summary", "all"] = "all"


class CodeResponse(BaseModel):
    operation: str
    language: str
    result: str
    analysis_id: int

