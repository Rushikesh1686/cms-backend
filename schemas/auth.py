# ─────────────────────────────────────────────────────────────
#  schemas/auth.py  –  Authentication Request & Response Schemas
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Pydantic schemas for auth endpoints. Includes strict password strength
#    validation regex to enforce security policies.
# ─────────────────────────────────────────────────────────────

import re
from pydantic import BaseModel, EmailStr, field_validator


class RegisterIn(BaseModel):
    """
    Input schema for User Registration.
    Includes validation rules for email, phone_no, names, and strong password requirements.
    """
    username: str
    email: EmailStr
    password: str
    first_name: str | None = None
    last_name: str | None = None
    phone_no: str | None = None
    address: str | None = None

    @field_validator("phone_no")
    def validate_phone_number(cls, value: str | None) -> str | None:
        """
        Phone number validation rule:
        - Optional field
        - Must contain 10-15 digits if provided (optional leading +)
        """
        if value is not None and value.strip():
            clean_phone = value.strip()
            if not re.match(r"^\+?[0-9]{10,15}$", clean_phone):
                raise ValueError("Invalid phone number format. Must contain 10 to 15 digits.")
            return clean_phone
        return None

    @field_validator("password")
    def validate_password_strength(cls, value: str) -> str:
        """
        Industry-level Password Validation Rule:
        - Minimum 8 characters
        - At least 1 uppercase letter
        - At least 1 lowercase letter
        - At least 1 digit
        - At least 1 special character (@, $, !, %, *, ?, &)
        """
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if len(value) > 72:
            raise ValueError("Password cannot exceed 72 characters.")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter.")
        if not re.search(r"[0-9]", value):
            raise ValueError("Password must contain at least one number.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
            raise ValueError("Password must contain at least one special character.")
        return value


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
