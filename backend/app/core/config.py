from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Tenant Chatbot Agent"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "YOUR_SUPER_SECRET_KEY_CHANGE_IN_PROD"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8 
    
    # Database
    DATABASE_URL: str = "sqlite:///./sql_app.db"

    # CORS & Security
    BACKEND_CORS_ORIGINS: List[str] = ["*"] # In prod, this should be specific
    
    # Auth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    JWT_SECRET_KEY: str = "CHANGE_THIS_TO_A_SECURE_SECRET"
    ALGORITHM: str = "HS256"

    class Config:
        env_file = ".env"

settings = Settings()
