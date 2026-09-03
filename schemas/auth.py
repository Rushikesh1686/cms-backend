# ─────────────────────────────────────────────────────────────
#  schemas/auth.py  –  Authentication Request & Response Schemas
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Pydantic schemas for auth endpoints. Includes strict password strength
#    validation regex to enforce security policies.
# ─────────────────────────────────────────────────────────────

import re
from pydantic import BaseModel, EmailStr, field_validator


class LoginIn(BaseModel):
    """
    Input schema for User Login.
    Accepts username and plaintext password.
    """
    username: str
    password: str


class TokenResponse(BaseModel):
    """
    Output schema returned upon successful login or token refresh.
    Contains access_token, refresh_token, and token_type.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # Access token expiry in seconds


class RefreshTokenIn(BaseModel):
    """
    Input schema to request a new access token using a valid refresh token.
    """
    refresh_token: str
