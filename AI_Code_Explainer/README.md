# AI Code Explainer

AI Code Explainer is a full-stack Python application for explaining, debugging, optimizing, and documenting source code. It includes JWT authentication, MySQL/SQLAlchemy persistence, LangGraph routing, LLM providers, GitHub repository analysis, and project-specific ChromaDB retrieval.

## Project structure

```text
AI_Code_Explainer/
  backend/app/
    agents/       LangGraph multi-agent workflow
    rag/          ChromaDB indexing and retrieval
    routes/       FastAPI endpoints
    services/     LLM, GitHub, and analysis services
    models/       SQLAlchemy entities
    schemas/      Pydantic request/response models
  frontend/app.py Streamlit UI
  database/schema.sql  MySQL schema
  samples/             Python, Java, and JavaScript examples
  docs/
```

## Windows setup

Use Python 3.11 (Python 3.14 currently lacks compatible wheels for several pinned AI dependencies).

Run all commands from PowerShell in the project folder.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
python -m pip install pytest
Copy-Item .env.example backend\.env
```

Edit `backend\.env` and set at least:

- `DATABASE_URL`: use SQLite for local testing, for example `sqlite:///./ai_code_explainer.db`, or MySQL.
- `LLM_PROVIDER`: `gemini` or `openai`.
- `GEMINI_API_KEY` or `OPENAI_API_KEY`.
- `JWT_SECRET_KEY`: a long random value.
- `CHROMA_PERSIST_DIRECTORY`: keep `./chroma_db`.

Before starting the full application, verify the Gemini connection from the
backend folder:

```powershell
cd backend
..\.venv\Scripts\python.exe -m app.services.gemini_connection
```

The check makes a minimal Gemini request and reports only success or a
sanitized error. Restart the backend after changing `backend\.env`; operating
system environment variables named `GEMINI_API_KEY` take precedence over the
file value.

For MySQL:

```powershell
mysql -u root -p < database\schema.sql
```

Set `DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:3306/ai_code_explainer`.

## Run locally

Terminal 1:

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API is documented at `http://127.0.0.1:8000/docs`.

Terminal 2:

```powershell
cd frontend
..\.venv\Scripts\Activate.ps1
$env:BACKEND_URL="http://127.0.0.1:8000"
streamlit run app.py
```

Open `http://localhost:8501`.

## Tests

```powershell
cd backend
python -m pytest -q
python -m compileall -q app
```

## API

- `POST /auth/register`
- `POST /auth/login`
- `POST /code/explain`
- `POST /code/debug`
- `POST /code/optimize`
- `POST /code/documentation`
- `POST /code/upload`
- `POST /github/analyze`
- `POST /rag/index`
- `POST /rag/chat`
- `GET /history`
- `GET /history/{id}`
- `DELETE /history/{id}`
- `GET /health`

All code-analysis, history, GitHub, and RAG endpoints require a bearer JWT.

## GitHub upload

```powershell
git init
git add .
git commit -m "Initial AI Code Explainer implementation"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-code-explainer.git
git push -u origin main
```

## Render deployment

1. Create a hosted MySQL database and set `DATABASE_URL`.
2. Create a Render Blueprint from `render.yaml`, or create a Python Web Service.
3. Set `GEMINI_API_KEY` or `OPENAI_API_KEY`, `JWT_SECRET_KEY`, and `CHROMA_PERSIST_DIRECTORY` as environment variables.
4. Use `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
5. Attach persistent disk storage for `/opt/render/project/src/chroma_db` if repository-scale RAG indexing must survive restarts.

## Hugging Face Spaces deployment

1. Create a Streamlit Space.
2. Upload `frontend/app.py` and `frontend/requirements.txt`.
3. Set the Space secret `BACKEND_URL` to the deployed Render API URL.
4. Ensure the backend CORS and `/health` endpoint are reachable.

## Security

Never commit `.env` files or API keys. Uploaded code is analyzed but never executed. GitHub access is limited to readable public repository files unless a private-repository token is explicitly configured.
