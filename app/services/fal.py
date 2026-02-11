"""
FAL AI API service for image generation
"""
import os
from typing import Optional

import httpx

from app.config import get_settings

settings = get_settings()

FAL_API_BASE = "https://fal.run"


async def generate_avatar_image(
    avatar_id: str,
    reference_image_url: Optional[str],
    prompt: str,
    style: Optional[str] = None
) -> str:
    """
    Generate image using FAL AI API
    
    Args:
        avatar_id: The avatar ID
        reference_image_url: URL to reference image
        prompt: User's prompt
        style: Style modifier
    
    Returns:
        URL to generated image
    """
    if not settings.FAL_KEY:
        raise ValueError("FAL_KEY not configured")
    
    # Build the prompt
    full_prompt = prompt
    if style:
        full_prompt = f"{prompt}, {style} style"
    
    # For now, return a placeholder implementation
    # This would use FAL's API to generate the image
    # Example using fal-client or direct HTTP requests
    
    headers = {
        "Authorization": f"Key {settings.FAL_KEY}",
        "Content-Type": "application/json"
    }
    
    # Example endpoint for image generation
    # Replace with actual FAL endpoint based on your subscription
    payload = {
        "prompt": full_prompt,
        "image_url": reference_image_url,
        "num_images": 1,
    }
    
    # For development/testing without actual API key, return a placeholder
    if settings.DEBUG:
        return f"https://placehold.co/1024x1024?text=Avatar+{avatar_id[:8]}"
    
    async with httpx.AsyncClient() as client:
        # Example call - replace with actual FAL endpoint
        response = await client.post(
            f"{FAL_API_BASE}/fal-ai/flux/dev",  # Example endpoint
            headers=headers,
            json=payload,
            timeout=120.0
        )
        response.raise_for_status()
        result = response.json()
        
        # Extract image URL from response
        # Structure depends on actual FAL API response
        image_url = result.get("images", [{}])[0].get("url")
        
        if not image_url:
            raise ValueError("No image URL in response")
        
        return image_url
