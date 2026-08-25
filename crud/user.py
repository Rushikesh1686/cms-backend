# ─────────────────────────────────────────────────────────────
#  crud/user.py  –  Database Query Functions for User Operations
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Encapsulates all SQLAlchemy queries and operations related to Users.
#    Keeps database interaction clean and separated from HTTP router logic.
# ─────────────────────────────────────────────────────────────

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.user import User
from schemas.user import UserCreate


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """
    Fetches a single user record by unique ID.
    """
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """
    Fetches a single user record by unique username.
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """
    Fetches a single user record by unique email address.
    """
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """
    Fetches a paginated list of user records.
    """
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user_in: UserCreate) -> User:
    """
    Creates and persists a new User record in the database.
    """
    db_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=user_in.hashed_password,
        role=user_in.role or "USER",
        first_name=user_in.first_name,
        last_name=user_in.last_name,
        phone_no=user_in.phone_no,
        address=user_in.address,
        created_by=user_in.created_by,
        created_on=func.now(),
        updated_by=user_in.updated_by,
        updated_on=func.now()
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
