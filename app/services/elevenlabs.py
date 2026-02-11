"""
ElevenLabs API service for voice generation
"""
import tempfile
from typing import Optional, Tuple

import httpx

from app.config import get_settings
from app.services.storage import upload_file

settings = get_settings()

ELEVENLABS_API_BASE = "https://api.elevenlabs.io/v1"


async def generate_voice(
    voice_id: str,
    text: str,
    emotion: Optional[str] = None,
    model_id: str = "eleven_multilingual_v2"
) -> Tuple[str, float]:
    """
    Generate voice using ElevenLabs API
    
    Args:
        voice_id: The voice ID
        text: Text to synthesize
        emotion: Emotion modifier (optional)
        model_id: Model to use
    
    Returns:
        Tuple of (audio_url, duration_seconds)
    """
    if not settings.ELEVENLABS_API_KEY:
        raise ValueError("ELEVENLABS_API_KEY not configured")
    
    headers = {
        "xi-api-key": settings.ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    
    # Build payload
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
        }
    }
    
    # Add emotion if specified
    if emotion:
        payload["voice_settings"]["style"] = 0.5
        # Note: ElevenLabs doesn't have direct emotion parameter
        # You might need to prefix text with emotion instructions
    
    # For development/testing without actual API key
    if settings.DEBUG and not settings.ELEVENLABS_API_KEY:
        # Return a placeholder
        return f"https://placehold.co/400x100?text=Audio+Placeholder", len(text) / 5
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{ELEVENLABS_API_BASE}/text-to-speech/{voice_id}",
            headers=headers,
            json=payload,
            timeout=60.0
        )
        response.raise_for_status()
        
        # Get audio content
        audio_content = response.content
        
        # Estimate duration (rough calculation)
        # Actual duration would require audio analysis
        duration = len(text) / 5  # ~5 chars per second for Chinese
        
        # Save to temp file and upload to R2
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp.write(audio_content)
            tmp_path = tmp.name
        
        # Upload to R2
        import uuid
        file_key = f"audio/{uuid.uuid4()}.mp3"
        
        with open(tmp_path, "rb") as f:
            audio_url = await upload_file(f, file_key, content_type="audio/mpeg")
        
        # Clean up temp file
        import os
        os.unlink(tmp_path)
        
        return audio_url, duration
