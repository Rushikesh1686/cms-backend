# ─────────────────────────────────────────────────────────────
#  models/user.py  –  User Database Table Definition
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Defines the 'users' table structure in PostgreSQL.
#    Includes fields for authentication, RBAC role, account status,
#    and audit timestamps.
# ─────────────────────────────────────────────────────────────

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """
    User Table ORM Model.
    Represents registered accounts in the CMS database.
    """

    __tablename__ = "users"

    # Primary key ID (auto-incrementing integer)
    id = Column(Integer, primary_key=True, index=True)

    # Unique username for login identification
    username = Column(String(50), unique=True, index=True, nullable=False)

    # Unique user email address
    email = Column(String(255), unique=True, index=True, nullable=False)

    # Salted Bcrypt password hash (NEVER plaintext)
    hashed_password = Column(String(255), nullable=False)

    # Role-Based Access Control (RBAC): "ADMIN", "EDITOR", "USER"
    role = Column(String(20), default="USER", nullable=False)
    # user_role = Column(String(20), default="USER", nullable=False)

    # User Personal Profile Fields
    first_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    phone_no = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)

    # Account activation flag (default True)
    is_active = Column(Boolean, default=True, nullable=False)

    # New Audit Fields
    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
