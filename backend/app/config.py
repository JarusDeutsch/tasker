from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    supabase_url: str = ""
    supabase_key: str = ""
    
    # CORS - для Angular фронтенда (по умолчанию localhost:4200)
    cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
