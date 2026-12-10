from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import AnalysisHistory, CodeAnalysis, User
from app.schemas.code import (
    CodeRequest,
    CodeResponse,
    DebugRequest,
    DocumentationRequest,
    OptimizeRequest,
)
from app.services.analysis_service import analyze_code
from app.utils.language import detect_language
from app.utils.security import get_current_user

router = APIRouter(prefix="/code", tags=["Code Analysis"])

MAX_UPLOAD_BYTES = 500_000


def save_analysis(
    db: Session,
    user: User,
    operation: str,
    code: str,
    language: str,
    result: str,
    project_id: int | None = None,
) -> CodeAnalysis:
    analysis = CodeAnalysis(
        user_id=user.id,
        project_id=project_id,
        operation=operation,
        language=language,
        source_code=code,
        result=result,
    )
    db.add(analysis)
    db.flush()
    db.add(
        AnalysisHistory(
            user_id=user.id,
            analysis_id=analysis.id,
            title=f"{operation.title()} - {language}",
        )
    )
    db.commit()
    db.refresh(analysis)
    return analysis


@router.post("/explain", response_model=CodeResponse)
async def explain(payload: CodeRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    language = detect_language(payload.code, payload.language)
    result = await analyze_code("explain", payload.code, language, payload.depth)
    analysis = save_analysis(db, user, "explain", payload.code, language, result, payload.project_id)
    return CodeResponse(operation="explain", language=language, result=result, analysis_id=analysis.id)


@router.post("/debug", response_model=CodeResponse)
async def debug_code(payload: DebugRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    language = detect_language(payload.code, payload.language)
    result = await analyze_code("debug", payload.code, language)
    analysis = save_analysis(db, user, "debug", payload.code, language, result, payload.project_id)
    return CodeResponse(operation="debug", language=language, result=result, analysis_id=analysis.id)


@router.post("/optimize", response_model=CodeResponse)
async def optimize(payload: OptimizeRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    language = detect_language(payload.code, payload.language)
    result = await analyze_code("optimize", payload.code, language)
    analysis = save_analysis(db, user, "optimize", payload.code, language, result, payload.project_id)
    return CodeResponse(operation="optimize", language=language, result=result, analysis_id=analysis.id)


@router.post("/documentation", response_model=CodeResponse)
async def documentation(payload: DocumentationRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    language = detect_language(payload.code, payload.language)
    result = await analyze_code("documentation", payload.code, language)
    analysis = save_analysis(db, user, "documentation", payload.code, language, result, payload.project_id)
    return CodeResponse(operation="documentation", language=language, result=result, analysis_id=analysis.id)


@router.post("/upload")
async def upload(file: UploadFile = File(...), user: User = Depends(get_current_user)):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        return {"detail": "File exceeds the 500 KB upload limit"}
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return {"detail": "Only UTF-8 text source files are supported"}
    language = detect_language(text)
    return {"filename": file.filename, "language": language, "code": text}

