from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    # Database Configuration
    database_url: str
    
    # Celery & Redis Configuration
    # Renamed from redis_url to be specific for Celery
    celery_broker_url: str
    celery_result_backend: str
    
    # AI Service Configuration
    openai_api_key: str
    gemini_api_key: str
    ai_service: Literal["openai", "gemini"] = "openai"
    
    # Slack Configuration
    slack_bot_token: str
    slack_channel_id: str
    
    # Brevo Configuration
    brevo_api_key: str
    brevo_sender_email: str
    
    # Application Configuration
    app_name: str = "Smart Content Moderator API"
    debug: bool = False
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()