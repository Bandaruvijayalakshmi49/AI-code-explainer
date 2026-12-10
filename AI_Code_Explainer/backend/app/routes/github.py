from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CodeFile, Project, User
from app.rag.rag_service import index_files
from app.schemas.github import GitHubAnalyzeRequest
from app.services.github_service import fetch_repository
from app.services.llm_service import generate_text
from app.utils.security import get_current_user

router = APIRouter(prefix="/github", tags=["GitHub"])


@router.post("/analyze")
async def analyze_repository(
    payload: GitHubAnalyzeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    repository_url = str(payload.repository_url)
    try:
        files, branch = await fetch_repository(repository_url)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not retrieve the GitHub repository: {exc}")

    if not files:
        raise HTTPException(status_code=404, detail="No readable source files were found")

    project_name = repository_url.rstrip("/").split("/")[-1].removesuffix(".git")
    project = Project(
        name=project_name,
        github_url=repository_url,
        description=f"Analyzed public repository on branch {branch}",
        owner_id=user.id,
    )
    db.add(project)
    db.flush()

    source_summary = []
    for item in files[:50]:
        code_file = CodeFile(
            project_id=project.id,
            file_path=item["path"],
            language=item["path"].rsplit(".", 1)[-1] if "." in item["path"] else "text",
            content=item["content"][:100_000],
        )
        db.add(code_file)
        source_summary.append(f"{item['path']} ({item['size']} bytes)")

    indexed = index_files(project.id, files[:50])
    db.commit()
    context = "\n".join(source_summary[:100])
    result = await generate_text(
        "You are a repository analysis agent. Ground the explanation in the retrieved file inventory.",
        "Analyze this public repository inventory and explain the likely project structure, "
        "important modules, dependencies visible from filenames, and suggested areas to inspect.\n\n"
        f"Repository: {repository_url}\nBranch: {branch}\nFiles:\n{context}",
    )
    return {
        "project_id": project.id,
        "repository_url": repository_url,
        "branch": branch,
        "file_count": len(files),
        "indexed_chunks": indexed,
        "result": result,
    }
