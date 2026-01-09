from pathlib import Path
from pydantic_settings import BaseSettings

ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    ENV: str = "development"

    GENAI_API_KEY: str
    OPENAI_API_KEY: str | None = None
    GROQ_API_KEY: str | None = None

    CHROMA_DB_PATH: str = str(ROOT / "vector_db")
    RAG_MODEL_NAME: str = "models/gemini-2.5-flash"
    
    # Tuning parameters
    CHUNK_SIZE: int = 500           # Characters per chunk
    CHUNK_OVERLAP: int = 50         # Overlap between chunks
    SIMILARITY_THRESHOLD: float = 0.8  # Distance threshold for relevance
    TOP_K_RESULTS: int = 5          # Number of context chunks to retrieve
    
    # Embedding parameters
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    EMBEDDING_DIMENSION: int = 768
    
    # Generation parameters
    GENERATION_TEMPERATURE: float = 0.7
    GENERATION_MAX_TOKENS: int = 1024
    
    # Cache settings
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 3600
    CACHE_MAX_SIZE: int = 1000
    
    # Cloud storage (Pinecone)
    PINECONE_API_KEY: str | None = None
    PINECONE_INDEX_NAME: str = "mindclone-vectors"
    USE_CLOUD_STORAGE: bool = False
    
    # Fine-tuning
    FINE_TUNED_MODEL_NAME: str | None = None
    USE_FINE_TUNED_MODEL: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
