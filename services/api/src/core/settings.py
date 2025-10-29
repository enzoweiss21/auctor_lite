"""Application settings and configuration."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI
    openai_api_key: str
    embed_model: str = "text-embedding-3-small"
    gen_model: str = "gpt-4o-mini"
    
    # Pinecone (optional if using Chroma)
    pinecone_api_key: str = ""
    pinecone_index: str = "auctor-lite"
    
    # Vector store toggle
    use_chroma_fallback: bool = False
    
    # Auth
    auth_token: str = "dev-secret"
    
    # Chunking
    chunk_size: int = 800  # words
    chunk_overlap: int = 120  # words
    
    # Retrieval
    top_k: int = 5
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Global settings instance
settings = Settings()

