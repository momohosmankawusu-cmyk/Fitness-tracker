"""
Configuration settings for the Fitness Tracker API.
Loads environment variables from .env file.
"""
from pydantic_settings import BaseSettings
from pydantic import BaseModel

class UserRegister(BaseModel):
    username: str
    email: str
    password: str



class Settings(BaseSettings):
    """Application configuration from environment variables."""
    
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
