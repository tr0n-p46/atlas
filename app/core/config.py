# app/core/config.py
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProviderConfig(BaseModel):
    type: Literal["openai_compatible", "anthropic"]
    base_url: str
    api_key: str
    default_model: str


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = Field(..., alias="GROQ_API_KEY")  # now a real class-level field

    ollama_base_url: str = Field(default="http://localhost:11434/v1", alias="OLLAMA_BASE_URL")

    kafka_bootstrap_servers: str = Field(default="localhost:9094", alias="KAFKA_BOOTSTRAP_SERVERS")

    database_url: str = Field(
        default="postgresql+asyncpg://atlas:atlas@localhost:5432/atlas",
        alias="DATABASE_URL",
    )

    storage_dir: str = Field(default="./storage/uploads", alias="STORAGE_DIR")

    embedding_model: str = Field(default="nomic-embed-text", alias="EMBEDDING_MODEL")
    
    embedding_dimensions: int = Field(default=768, alias="EMBEDDING_DIMENSIONS")

    @property
    def providers(self) -> dict[str, ProviderConfig]:
        return {
            "groq": ProviderConfig(
                type="openai_compatible",
                base_url="https://api.groq.com/openai/v1",
                api_key=self.groq_api_key,
                default_model="llama-3.3-70b-versatile",
            ),
            "ollama": ProviderConfig(
                type="openai_compatible",
                base_url=self.ollama_base_url,
                api_key="ollama",
                default_model="llama3.2",
            ),
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()