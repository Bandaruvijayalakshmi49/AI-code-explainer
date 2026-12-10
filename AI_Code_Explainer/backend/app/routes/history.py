from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import AnalysisHistory, CodeAnalysis, User
from app.utils.security import get_current_user

router = APIRouter(prefix="/history", tags=["Analysis History"])


@router.get("")
def list_history(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    statement = (
        select(AnalysisHistory)
        .where(AnalysisHistory.user_id == user.id)
        .order_by(AnalysisHistory.created_at.desc())
    )
    if search:
        statement = statement.where(AnalysisHistory.title.ilike(f"%{search}%"))
    rows = db.scalars(statement).all()
    return [
        {
            "id": row.id,
            "analysis_id": row.analysis_id,
            "title": row.title,
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]


@router.get("/{history_id}")
def get_history(history_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.get(AnalysisHistory, history_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="History record not found")
    analysis = db.get(CodeAnalysis, row.analysis_id)
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
    return {
        "id": row.id,
        "analysis_id": analysis.id,
        "operation": analysis.operation,
        "language": analysis.language,
        "source_code": analysis.source_code,
        "result": analysis.result,
        "created_at": row.created_at.isoformat(),
    }


@router.delete("/{history_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_history(history_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.get(AnalysisHistory, history_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="History record not found")
    analysis = db.get(CodeAnalysis, row.analysis_id)
    db.delete(row)
    if analysis is not None:
        db.delete(analysis)
    db.commit()

