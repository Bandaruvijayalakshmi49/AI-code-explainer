import base64
import re
from urllib.parse import urlparse

import httpx

from app.config import get_settings
from app.rag.rag_service import SUPPORTED_EXTENSIONS


def parse_github_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    if parsed.hostname != "github.com":
        raise ValueError("Only github.com repository URLs are supported")
    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) < 2:
        raise ValueError("Repository URL must include owner and repository")
    return parts[0], parts[1].removesuffix(".git")


async def fetch_repository(repository_url: str) -> tuple[list[dict], str]:
    owner, repo = parse_github_url(repository_url)
    settings = get_settings()
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    async with httpx.AsyncClient(timeout=30, follow_redirects=True, headers=headers) as client:
        repo_response = await client.get(f"https://api.github.com/repos/{owner}/{repo}")
        repo_response.raise_for_status()
        repository = repo_response.json()
        default_branch = repository.get("default_branch", "main")

        tree_response = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}",
            params={"recursive": "1"},
        )
        tree_response.raise_for_status()
        tree = tree_response.json().get("tree", [])

    files = []
    total_bytes = 0
    for item in tree:
        if item.get("type") != "blob":
            continue
        path = item.get("path", "")
        if "/." in f"/{path}" or re.search(r"(node_modules|vendor|dist|build)/", path):
            continue
        suffix = "." + path.rsplit(".", 1)[-1] if "." in path else ""
        if suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if item.get("size", 0) > 100_000:
            continue
        total_bytes += item.get("size", 0)
        if total_bytes > 2_000_000:
            break
        files.append({"path": path, "size": item.get("size", 0), "url": item.get("url")})

    async with httpx.AsyncClient(timeout=30, headers=headers) as client:
        for item in files:
            response = await client.get(item["url"])
            response.raise_for_status()
            payload = response.json()
            content = payload.get("content", "")
            try:
                item["content"] = base64.b64decode(content).decode("utf-8")
            except (UnicodeDecodeError, ValueError):
                item["content"] = ""
    return [item for item in files if item["content"].strip()], default_branch
