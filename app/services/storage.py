"""
Cloudflare R2 storage service (S3-compatible)
"""
import io
from typing import Optional, Union

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.config import get_settings

settings = get_settings()


def get_s3_client():
    """Get S3 client configured for R2"""
    if not settings.r2_endpoint:
        raise ValueError("R2 endpoint not configured")
    
    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4"),
        region_name="auto"
    )


async def upload_file(
    file_data: Union[bytes, io.BytesIO],
    key: str,
    content_type: Optional[str] = None
) -> str:
    """
    Upload a file to R2
    
    Args:
        file_data: File content or file-like object
        key: Object key (path in bucket)
        content_type: MIME type
    
    Returns:
        Public URL to the file
    """
    if not all([settings.R2_ACCESS_KEY_ID, settings.R2_SECRET_ACCESS_KEY, settings.r2_endpoint]):
        # For development without R2 configured, return a placeholder
        if settings.DEBUG:
            return f"https://placehold.co/400x400?text={key}"
        raise ValueError("R2 storage not configured")
    
    s3 = get_s3_client()
    
    # Convert bytes to BytesIO if needed
    if isinstance(file_data, bytes):
        file_data = io.BytesIO(file_data)
    
    # Ensure we're at the beginning of the file
    if hasattr(file_data, 'seek'):
        file_data.seek(0)
    
    extra_args = {}
    if content_type:
        extra_args["ContentType"] = content_type
    
    try:
        s3.upload_fileobj(
            file_data,
            settings.R2_BUCKET_NAME,
            key,
            ExtraArgs=extra_args
        )
        
        # Return public URL
        # R2 public URLs are typically: https://<account_id>.r2.cloudflarestorage.com/<bucket>/<key>
        # Or if using custom domain: https://<custom-domain>/<key>
        public_url = f"{settings.r2_endpoint}/{settings.R2_BUCKET_NAME}/{key}"
        return public_url
        
    except ClientError as e:
        raise ValueError(f"Failed to upload file: {e}")


async def delete_file(key: str) -> bool:
    """
    Delete a file from R2
    
    Args:
        key: Object key
    
    Returns:
        True if deleted successfully
    """
    if not all([settings.R2_ACCESS_KEY_ID, settings.R2_SECRET_ACCESS_KEY, settings.r2_endpoint]):
        if settings.DEBUG:
            return True
        raise ValueError("R2 storage not configured")
    
    s3 = get_s3_client()
    
    try:
        s3.delete_object(Bucket=settings.R2_BUCKET_NAME, Key=key)
        return True
    except ClientError as e:
        raise ValueError(f"Failed to delete file: {e}")


async def get_file_url(key: str, expiration: int = 3600) -> str:
    """
    Get a presigned URL for a file
    
    Args:
        key: Object key
        expiration: URL expiration time in seconds
    
    Returns:
        Presigned URL
    """
    if not all([settings.R2_ACCESS_KEY_ID, settings.R2_SECRET_ACCESS_KEY, settings.r2_endpoint]):
        if settings.DEBUG:
            return f"https://placehold.co/400x400?text={key}"
        raise ValueError("R2 storage not configured")
    
    s3 = get_s3_client()
    
    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.R2_BUCKET_NAME, "Key": key},
            ExpiresIn=expiration
        )
        return url
    except ClientError as e:
        raise ValueError(f"Failed to generate URL: {e}")
