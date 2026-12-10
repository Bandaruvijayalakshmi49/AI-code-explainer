from pydantic import BaseModel, HttpUrl


class GitHubAnalyzeRequest(BaseModel):
    repository_url: HttpUrl

