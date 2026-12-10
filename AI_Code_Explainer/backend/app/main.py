from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import Base, engine
from app.models import models
from app.routes.auth import router as auth_router
from app.routes.code import router as code_router
from app.routes.history import router as history_router
from app.routes.github import router as github_router
from app.routes.rag import router as rag_router
from app.services.llm_service import LLMConfigurationError, LLMProviderError

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="AI-powered code analysis platform with RAG and LangGraph workflows.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(LLMConfigurationError)
async def llm_config_handler(request: Request, exc: LLMConfigurationError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(LLMProviderError)
async def llm_provider_handler(request: Request, exc: LLMProviderError):
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(code_router)
app.include_router(history_router)
app.include_router(github_router)
app.include_router(rag_router)


@app.get("/health")
def health():
    return {"status": "healthy", "service": settings.app_name}

