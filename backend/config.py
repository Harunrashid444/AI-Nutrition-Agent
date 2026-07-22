"""
Application configuration — loaded from environment variables.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # IBM watsonx.ai
    WATSONX_API_KEY: str = ""
    WATSONX_PROJECT_ID: str = ""
    WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"

    # IBM Watson Speech-to-Text
    STT_API_KEY: str = ""
    STT_URL: str = "https://api.us-south.speech-to-text.watson.cloud.ibm.com"

    # IBM Cloud Object Storage
    COS_API_KEY: str = ""
    COS_INSTANCE_CRN: str = ""
    COS_ENDPOINT: str = "https://s3.us-south.cloud-object-storage.appdomain.cloud"
    COS_BUCKET: str = "nutrition-agent-bucket"

    # PostgreSQL
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/nutrition_agent"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Milvus
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "nutrition_knowledge"

    # JWT
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24h

    # Granite model IDs
    GRANITE_FAST_MODEL: str = "ibm/granite-3-2b-instruct"
    GRANITE_MAIN_MODEL: str = "ibm/granite-13b-chat-v2"
    GRANITE_DEEP_MODEL: str = "ibm/granite-34b-code-instruct"
    GRANITE_EMBED_MODEL: str = "ibm/slate-125m-english-rtrvr"

    # RAG
    RAG_TOP_K: int = 5
    RAG_SIMILARITY_THRESHOLD: float = 0.72

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
