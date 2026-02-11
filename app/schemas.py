"""
Pydantic schemas for request/response validation
"""
import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ==================== User Schemas ====================

class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    plan: str
    created_at: datetime


# ==================== Token Schemas ====================

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None


# ==================== Avatar Schemas ====================

class AvatarBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    style: Optional[str] = Field(None, max_length=50)
    voice_id: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class AvatarCreate(AvatarBase):
    pass


class AvatarUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    style: Optional[str] = Field(None, max_length=50)
    voice_id: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class AvatarResponse(AvatarBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    user_id: uuid.UUID
    reference_image_url: Optional[str]
    created_at: datetime
    updated_at: datetime


class AvatarListResponse(BaseModel):
    items: List[AvatarResponse]
    total: int


# ==================== Reference Image ====================

class ReferenceImageResponse(BaseModel):
    avatar_id: uuid.UUID
    image_url: str


# ==================== Generate Schemas ====================

class GenerateImageRequest(BaseModel):
    avatar_id: uuid.UUID
    prompt: str = Field(..., min_length=1, max_length=1000)
    style: Optional[str] = Field(None, max_length=50)


class GenerateImageResponse(BaseModel):
    image_url: str
    task_id: Optional[str] = None


class GenerateVoiceRequest(BaseModel):
    avatar_id: uuid.UUID
    text: str = Field(..., min_length=1, max_length=5000)
    emotion: Optional[str] = Field(None, max_length=50)


class GenerateVoiceResponse(BaseModel):
    audio_url: str
    duration_seconds: float


class GenerateVideoRequest(BaseModel):
    avatar_id: uuid.UUID
    script: str = Field(..., min_length=1, max_length=10000)
    background: Optional[str] = Field(None, max_length=100)


class GenerateVideoResponse(BaseModel):
    video_url: str
    task_id: Optional[str] = None


# ==================== Quota Schemas ====================

class QuotaInfo(BaseModel):
    plan: str
    resources: dict
    

class QuotaDetail(BaseModel):
    resource: str
    used: int
    limit: int
    remaining: int
    unlimited: bool = False


class QuotaResponse(BaseModel):
    plan: str
    quotas: List[QuotaDetail]


# ==================== Billing Schemas ====================

class UpgradeRequest(BaseModel):
    plan: str = Field(..., pattern="^(lite|pro)$")
    success_url: str
    cancel_url: str


class UpgradeResponse(BaseModel):
    checkout_url: str
    session_id: str


class WebhookPayload(BaseModel):
    pass
