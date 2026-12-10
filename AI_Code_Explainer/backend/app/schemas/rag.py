from pydantic import BaseModel, Field


class RAGIndexRequest(BaseModel):
    project_id: int
    file_path: str = Field(min_length=1, max_length=500)
    content: str = Field(min_length=1, max_length=500_000)


class RAGChatRequest(BaseModel):
    project_id: int
    question: str = Field(min_length=1, max_length=2_000)

