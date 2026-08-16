from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/.env, resolved from this file's location so Settings() finds it
# regardless of the process's current working directory (e.g. when the seed
# script is run with cwd = repo root instead of backend/).
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    app_name: str = "IMS Intelligence — Mock FocusIMS API"
    environment: str = "dev"

    database_url: str = "postgresql+psycopg://ims:ims@localhost:5433/ims_intelligence"

    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 60 * 8

    ollama_base_url: str = "http://localhost:11434"
    # gemma3:1b for plain (non-tool-calling) chat — Stage 4's /api/chat.
    # Much faster on CPU-only hardware than qwen3 (an ~8B "thinking" model).
    ollama_model: str = "gemma3:1b"
    # qwen2.5:3b-instruct for the agent — needs real tool-calling support,
    # which gemma3:1b doesn't have. Smaller and non-"thinking", so much
    # faster than qwen3 despite also supporting tools.
    agent_ollama_model: str = "qwen2.5:3b-instruct"

    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Local dev default assumes repo layout backend/ + data/ as siblings.
    # Docker overrides this via KB_DOCUMENTS_DIR since the compose volume
    # mounts data/ at /app/data (inside the backend container's WORKDIR)
    # rather than as a sibling of backend/.
    kb_documents_dir: str = str(BACKEND_DIR.parent / "data" / "knowledge_base")

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
