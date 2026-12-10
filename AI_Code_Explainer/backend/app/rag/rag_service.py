from pathlib import Path
from functools import lru_cache

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from app.config import get_settings


SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".cc", ".cpp",
    ".h", ".cs", ".go", ".rs", ".php", ".rb", ".swift", ".kt", ".sql",
    ".html", ".css", ".vue", ".svelte", ".md", ".json", ".yaml", ".yml",
}


@lru_cache(maxsize=64)
def get_collection(project_id: int):
    settings = get_settings()
    persist_directory = Path(settings.chroma_persist_directory)
    persist_directory.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist_directory))
    embedding = SentenceTransformerEmbeddingFunction(model_name=settings.embedding_model)
    return client.get_or_create_collection(
        name=f"project_{project_id}",
        embedding_function=embedding,
    )


def split_code(file_path: str, content: str, chunk_lines: int = 40) -> list[dict]:
    chunks = []
    lines = content.splitlines()
    for start in range(0, len(lines), chunk_lines):
        end = min(start + chunk_lines, len(lines))
        chunk_text = "\n".join(lines[start:end])
        if chunk_text.strip():
            chunks.append({
                "text": chunk_text,
                "file_path": file_path,
                "start_line": start + 1,
                "end_line": end,
            })
    return chunks


def index_text(project_id: int, file_path: str, content: str) -> int:
    collection = get_collection(project_id)
    chunks = split_code(file_path, content)
    if not chunks:
        return 0
    ids = [
        f"{project_id}:{file_path}:{chunk['start_line']}:{chunk['end_line']}"
        for chunk in chunks
    ]
    collection.upsert(
        ids=ids,
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{
            "file_path": chunk["file_path"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
        } for chunk in chunks],
    )
    return len(chunks)


def index_files(project_id: int, files: list[dict]) -> int:
    """Index multiple repository files in one embedding/upsert operation."""
    collection = get_collection(project_id)
    chunks = []
    for item in files:
        chunks.extend(split_code(item["path"], item["content"]))

    if not chunks:
        return 0

    ids = [
        f"{project_id}:{chunk['file_path']}:{chunk['start_line']}:{chunk['end_line']}"
        for chunk in chunks
    ]
    collection.upsert(
        ids=ids,
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{
            "file_path": chunk["file_path"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
        } for chunk in chunks],
    )
    return len(chunks)


def retrieve(project_id: int, question: str, limit: int = 8) -> list[dict]:
    collection = get_collection(project_id)
    if collection.count() == 0:
        return []
    result = collection.query(query_texts=[question], n_results=min(limit, collection.count()))
    rows = []
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    for document, metadata in zip(documents, metadatas):
        rows.append({
            "text": document,
            "file_path": metadata.get("file_path", "unknown"),
            "start_line": metadata.get("start_line"),
            "end_line": metadata.get("end_line"),
        })
    return rows
