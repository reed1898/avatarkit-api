"""
Generation router - image, voice, video
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.models.avatar import Avatar
from app.schemas import (
    GenerateImageRequest, GenerateImageResponse,
    GenerateVoiceRequest, GenerateVoiceResponse,
    GenerateVideoRequest, GenerateVideoResponse
)
from app.services.quota import check_and_consume_quota

router = APIRouter(prefix="/generate", tags=["Generation"])


@router.post("/image", response_model=GenerateImageResponse)
async def generate_image(
    request: GenerateImageRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate image with avatar"""
    # Check avatar exists and belongs to user
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == request.avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    # Check quota
    has_quota = await check_and_consume_quota(current_user.id, "image", current_user.plan)
    if not has_quota:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Image generation quota exceeded. Please upgrade your plan."
        )
    
    # Generate image using FAL
    from app.services.fal import generate_avatar_image
    
    try:
        image_url = await generate_avatar_image(
            avatar_id=str(avatar.id),
            reference_image_url=avatar.reference_image_url,
            prompt=request.prompt,
            style=request.style or avatar.style
        )
        
        return GenerateImageResponse(image_url=image_url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image generation failed: {str(e)}"
        )


@router.post("/voice", response_model=GenerateVoiceResponse)
async def generate_voice(
    request: GenerateVoiceRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate voice with avatar"""
    # Check avatar exists
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == request.avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    if not avatar.voice_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Avatar has no voice configured"
        )
    
    # Estimate duration (rough estimate: ~5 chars per second for Chinese, ~8 for English)
    estimated_duration = len(request.text) / 5
    
    # Check quota
    has_quota = await check_and_consume_quota(
        current_user.id, 
        "voice", 
        current_user.plan,
        amount=int(estimated_duration)
    )
    if not has_quota:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Voice generation quota exceeded. Please upgrade your plan."
        )
    
    # Generate voice using ElevenLabs
    from app.services.elevenlabs import generate_voice as generate_voice_service
    
    try:
        audio_url, duration = await generate_voice_service(
            voice_id=avatar.voice_id,
            text=request.text,
            emotion=request.emotion
        )
        
        return GenerateVoiceResponse(audio_url=audio_url, duration_seconds=duration)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Voice generation failed: {str(e)}"
        )


@router.post("/video", response_model=GenerateVideoResponse)
async def generate_video(
    request: GenerateVideoRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate video with avatar"""
    # Check avatar exists
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == request.avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    # Check quota
    has_quota = await check_and_consume_quota(current_user.id, "video", current_user.plan)
    if not has_quota:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Video generation quota exceeded. Please upgrade your plan."
        )
    
    # TODO: Implement video generation
    # This is a placeholder - actual implementation would use a video generation service
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Video generation coming soon"
    )
