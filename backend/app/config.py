from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # OpenAI
    openai_api_key: str = ""
    
    # Pinecone
    pinecone_api_key: str = "pcsk_3JncZu_R9jm4zgRU5fxKrJhzE4277oRH8o9CDzEtx1Z7jPgogUrnahSAUtDGZoGmrbCuGf"
    pinecone_environment: str = "us-east-1"
    pinecone_index_name: str = "pdf-qa-index"
    
    # Vector Store
    vector_store: str = "pinecone"  # or "chromadb"
    
    # Embedding
    embedding_model: str = "all-MiniLM-L6-v2"  # Free, open-source embedding model
    
    # LLM
    llm_model: str = "gpt-4"
    llm_temperature: float = 0.3
    llm_max_tokens: int = 500
    
    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Upload
    max_file_size: int = 10485760  # 10MB
    upload_dir: str = "uploads"
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
