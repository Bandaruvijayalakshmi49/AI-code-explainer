from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import ChatMessage, ChatSession, User
from app.rag.rag_service import index_text, retrieve
from app.schemas.rag import RAGChatRequest, RAGIndexRequest
from app.services.llm_service import generate_text
from app.utils.security import get_current_user

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post("/index")
def rag_index(
    payload: RAGIndexRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    chunk_count = index_text(payload.project_id, payload.file_path, payload.content)
    return {"project_id": payload.project_id, "indexed_chunks": chunk_count}


@router.post("/chat")
async def rag_chat(
    payload: RAGChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    chunks = retrieve(payload.project_id, payload.question)
    if not chunks:
        answer = "No indexed code is available for this project. Index source files or analyze a GitHub repository first."
        sources = []
    else:
        context = "\n\n".join(
            f"File: {chunk['file_path']} lines {chunk['start_line']}-{chunk['end_line']}\n{chunk['text']}"
            for chunk in chunks
        )
        answer = await generate_text(
            "You answer questions about source code using only the retrieved context. "
            "Cite file names and line ranges. If the context is insufficient, say so clearly.",
            f"Question: {payload.question}\n\nRetrieved code context:\n{context}",
        )
        sources = list(dict.fromkeys(
            f"{chunk['file_path']}:{chunk['start_line']}-{chunk['end_line']}"
            for chunk in chunks
        ))

    session = ChatSession(user_id=user.id, project_id=payload.project_id)
    db.add(session)
    db.flush()
    db.add(ChatMessage(session_id=session.id, role="user", content=payload.question))
    db.add(ChatMessage(
        session_id=session.id,
        role="assistant",
        content=answer,
        sources="\n".join(sources),
    ))
    db.commit()
    return {"answer": answer, "sources": sources}
