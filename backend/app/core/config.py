from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "change_me_in_production"
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    LLM_PROVIDER: str = "mock"       # mock | gemini | openai | grok
    LLM_MODEL: str = "gemini-2.5-flash"

    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GROK_API_KEY: str = ""

    DATABASE_URL: str = "sqlite+aiosqlite:///./telos.db"

    CHROMA_HOST: str = "chroma"
    CHROMA_PORT: int = 8000
    CHROMA_COLLECTION: str = "telos_knowledge"

    GRAPH_BACKEND: str = "networkx"
    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "telos_graph_pw"

    SLACK_WEBHOOK_URL: str = ""
    PROMETHEUS_URL: str = "http://localhost:9090"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
