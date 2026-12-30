from __future__ import annotations
from functools import lru_cache
from typing import Literal

from pydantic import Field,SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config =SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    app_name: str = "Praxis Enterprise AI Agent"
    app_env: Literal["development", "staging", "production"] = "development"
    app_debug: bool = True
    app_log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    # LLM provider settings
    llm_provider:Literal["groq","openai","anthropic"]="groq"
    llm_api_key: SecretStr = Field(..., description="API key for the active provider")
    llm_base_url_groq: str = "https://api.groq.com/openai/v1"
    llm_base_url_openai: str = "https://api.openai.com/v1"
    llm_base_url_anthropic: str = "https://api.anthropic.com/v1"

    llm_model_groq: str = "llama-3.3-70b-versatile"
    llm_model_openai: str = "gpt-4o-mini"
    llm_model_anthropic: str = "claude-3-5-haiku-20241022"

    llm_temperature: float = Field(0.2, ge=0.0, le=2.0)
    llm_max_tokens: int = Field(4096, ge=1, le=32768)
    llm_request_timeout: int = Field(60, ge=1, le=600)


    jwt_secret_key: str = "super-secret-dev-key-change-me-in-production-12345"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24  # 24 ساعة


    database_url: str = "postgresql+psycopg://praxis:praxis@localhost:5432/praxis_dev"
    # ---------- Memory ----------
    conversation_storage_dir: str = "data/conversations"
  
    # ---------- RAG (Phase 7) ----------
    rag_embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    rag_vector_db_dir: str = "data/vector_db"
    rag_chunk_size: int = Field(500, ge=100, le=2000)
    rag_chunk_overlap: int = Field(50, ge=0, le=500)
    rag_top_k: int = Field(4, ge=1, le=20)
    
    @property
    def llm_base_url(self) -> str:
        return {
            "groq":self.llm_base_url_groq,
            "openai":self.llm_base_url_openai,
            "anthropic":self.llm_base_url_anthropic,
        }[self.llm_provider]
    @property
    def llm_model(self) -> str:
        return {
            "groq":self.llm_model_groq,
            "openai":self.llm_model_openai,
            "anthropic":self.llm_model_anthropic,
        }[self.llm_provider]
    @field_validator("llm_api_key")
    @classmethod
    def validate_llm_api_key(cls, v: SecretStr) -> SecretStr:
        value = v.get_secret_value()
        if value in {"your_groq_api_key_here", ""}:
            raise ValueError(
                "LLM_API_KEY is placeholder or empty. "
                "Set a real value in .env file."
            )
        return v
@lru_cache
def get_settings() -> Settings:
    return Settings()