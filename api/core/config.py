from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "V2V Translator"
    OPENAI_API_KEY: str = "missing-key-for-dev"
    ELEVENLABS_API_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()
