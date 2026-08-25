# ─────────────────────────────────────────────────────────────
#  security.py  –  Password Hashing & JWT Token Cryptography
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Handles Bcrypt password hashing, verification, Access Token creation,
#    Refresh Token creation, and JWT decoding.
# ─────────────────────────────────────────────────────────────

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import JWTError, jwt
import bcrypt
from config import settings


def hash_password(plain_password: str) -> str:
    """
    Converts plaintext password into a salted Bcrypt hash string.
    Safely handles UTF-8 encoding and standard Bcrypt 72-byte max password limit.
    """
    pwd_bytes = plain_password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies if plaintext password matches the stored Bcrypt hash.
    """
    pwd_bytes = plain_password.encode("utf-8")[:72]
    hash_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(pwd_bytes, hash_bytes)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a signed JWT Access Token containing user identity (sub) and token_type ("access").
    """
    to_encode = data.copy()
    
    # Calculate expiry time (default from config or custom delta)
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Update payload with expiry time and token type
    to_encode.update({
        "exp": expire,
        "type": "access"
    })
    
    # Sign JWT with secret key and HS256 algorithm
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a signed JWT Refresh Token containing user identity (sub) and token_type ("refresh").
    """
    to_encode = data.copy()
    
    # Calculate expiry time (default days from config)
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    # Update payload with expiry time and token type
    to_encode.update({
        "exp": expire,
        "type": "refresh"
    })
    
    # Sign JWT with secret key and HS256 algorithm
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decodes and validates a JWT token string.
    Returns payload dictionary if valid, or None if invalid/expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None
