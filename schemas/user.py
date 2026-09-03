# ─────────────────────────────────────────────────────────────
#  schemas/user.py  –  User Profile Request & Response Schemas
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Pydantic schemas for user data representations.
#    Excludes sensitive fields like hashed_password from response models.
# ─────────────────────────────────────────────────────────────

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict, computed_field


class UserAdminCreate(BaseModel):
    """
    Schema used by Admins to create new user accounts via POST /users.
    """
    username: str
    email: EmailStr
    password: str
    role: str = "USER"
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_no: Optional[str] = None
    address: Optional[str] = None


class UserCreate(BaseModel):
    """
    Internal schema used when instantiating new User models.
    """
    username: str
    email: EmailStr
    hashed_password: str
    role: str = "USER"
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_no: Optional[str] = None
    address: Optional[str] = None
    created_by: Optional[int] = None
    updated_by: Optional[int] = None


class UserOut(BaseModel):
    """
    Public response schema for User profile information.
    Excludes sensitive fields like hashed_password.
    """
    id: int
    username: str
    email: EmailStr
    role: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_no: Optional[str] = None
    address: Optional[str] = None
    is_active: bool

    # Updated Output Fields
    created_by: Optional[int] = None
    created_on: datetime
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """
    Schema for updating user details (optional fields).
    """
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_no: Optional[str] = None
    address: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
