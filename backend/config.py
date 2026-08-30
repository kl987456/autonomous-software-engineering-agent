from functools import lru_cache
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
    secret_key:str="development-only-secret-change-me"
    mock_mode:bool=True
    allowed_repository_root:Path=Path("./safe-repositories")
    database_url:str="postgresql+asyncpg://agent:agent@localhost:5432/agent"
    redis_url:str="redis://localhost:6379/0"
    openai_api_key:str|None=None
    github_token:str|None=None
    @field_validator("secret_key")
    @classmethod
    def secure_secret(cls,v:str)->str:
        if len(v)<24: raise ValueError("SECRET_KEY must be at least 24 characters")
        return v

@lru_cache
def get_settings(): return Settings()

