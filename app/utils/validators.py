"""
Common validators
"""
import re
from typing import Optional


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength
    Returns (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    return True, None


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename"""
    # Remove any path components
    filename = filename.split('/')[-1].split('\\')[-1]
    # Remove any non-alphanumeric characters except dots and dashes
    filename = re.sub(r'[^\w\.-]', '_', filename)
    return filename
