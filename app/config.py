"""
AvatarKit API Configuration
"""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # App
    APP_NAME: str = "AvatarKit API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Database
    DATABASE_URL: str = "postgresql://avatarkit:avatarkit123@localhost:5432/avatarkit"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # FAL API
    FAL_KEY: Optional[str] = None
    
    # ElevenLabs
    ELEVENLABS_API_KEY: Optional[str] = None
    
    # Cloudflare R2
    R2_ACCOUNT_ID: Optional[str] = None
    R2_ACCESS_KEY_ID: Optional[str] = None
    R2_SECRET_ACCESS_KEY: Optional[str] = None
    R2_BUCKET_NAME: str = "avatarkit"
    R2_ENDPOINT_URL: Optional[str] = None
    
    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    
    # Quota Limits
    QUOTA_FREE_IMAGES: int = 10
    QUOTA_FREE_VOICE_SECONDS: int = 60
    QUOTA_FREE_VIDEOS: int = 0
    
    QUOTA_LITE_IMAGES: int = 100
    QUOTA_LITE_VOICE_SECONDS: int = 600
    QUOTA_LITE_VIDEOS: int = 5
    
    QUOTA_PRO_IMAGES: int = 500
    QUOTA_PRO_VOICE_SECONDS: int = -1  # Unlimited
    QUOTA_PRO_VIDEOS: int = 20
    
    @property
    def r2_endpoint(self) -> Optional[str]:
        if self.R2_ENDPOINT_URL:
            return self.R2_ENDPOINT_URL
        if self.R2_ACCOUNT_ID:
            return f"https://{self.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
        return None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
