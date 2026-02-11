"""
Avatar management router
"""
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.models.avatar import Avatar
from app.schemas import (
    AvatarCreate, AvatarUpdate, AvatarResponse, 
    AvatarListResponse, ReferenceImageResponse
)

router = APIRouter(prefix="/avatars", tags=["Avatars"])


@router.post("", response_model=AvatarResponse, status_code=status.HTTP_201_CREATED)
async def create_avatar(
    avatar_data: AvatarCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new avatar"""
    avatar = Avatar(
        user_id=current_user.id,
        name=avatar_data.name,
        style=avatar_data.style,
        voice_id=avatar_data.voice_id,
        description=avatar_data.description
    )
    db.add(avatar)
    await db.flush()
    
    return avatar


@router.get("", response_model=AvatarListResponse)
async def list_avatars(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """List user's avatars"""
    result = await db.execute(
        select(Avatar)
        .where(Avatar.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Avatar.created_at.desc())
    )
    avatars = result.scalars().all()
    
    # Get total count
    count_result = await db.execute(
        select(Avatar).where(Avatar.user_id == current_user.id)
    )
    total = len(count_result.scalars().all())
    
    return AvatarListResponse(items=list(avatars), total=total)


@router.get("/{avatar_id}", response_model=AvatarResponse)
async def get_avatar(
    avatar_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific avatar"""
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    return avatar


@router.put("/{avatar_id}", response_model=AvatarResponse)
async def update_avatar(
    avatar_id: uuid.UUID,
    avatar_data: AvatarUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update an avatar"""
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    # Update fields
    update_data = avatar_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(avatar, field, value)
    
    await db.flush()
    return avatar


@router.delete("/{avatar_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_avatar(
    avatar_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an avatar"""
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    await db.delete(avatar)
    return None


@router.post("/{avatar_id}/reference", response_model=ReferenceImageResponse)
async def upload_reference_image(
    avatar_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload reference image for avatar"""
    # Check avatar exists
    result = await db.execute(
        select(Avatar).where(
            and_(Avatar.id == avatar_id, Avatar.user_id == current_user.id)
        )
    )
    avatar = result.scalar_one_or_none()
    
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found"
        )
    
    # TODO: Upload to R2 storage
    # For now, return a placeholder URL
    # This will be implemented when storage service is ready
    
    from app.services.storage import upload_file
    
    try:
        file_url = await upload_file(
            file.file,
            f"avatars/{avatar_id}/reference_{file.filename}",
            content_type=file.content_type
        )
        avatar.reference_image_url = file_url
        await db.flush()
        
        return ReferenceImageResponse(avatar_id=avatar_id, image_url=file_url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )
