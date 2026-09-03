# ─────────────────────────────────────────────────────────────
#  routers/users.py  –  User Profile & Management Endpoints
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Endpoints for retrieving logged-in user profiles and listing users with RBAC.
# ─────────────────────────────────────────────────────────────

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.user import UserOut, UserCreate, UserUpdate, UserAdminCreate

from models.user import User
from crud.user import (
    get_users,
    get_user_by_id,
    get_user_by_email,
    get_user_by_username,
    create_user
)

# Import security helper for password hashing
from security import hash_password

# Initialize router with prefix /users
router = APIRouter(prefix="/users", tags=["Users"])


# ════════════════════════════════════════════════════════════
#  ROUTE 1: Get Current User Profile (PROTECTED)
#  GET /users/me
# ════════════════════════════════════════════════════════════
@router.get("/me", response_model=UserOut)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Returns profile information for the currently authenticated user.
    Requires Bearer JWT token in Authorization header.
    """
    return current_user


# ════════════════════════════════════════════════════════════
#  ROUTE 2: List All Users (PROTECTED - ADMIN & EDITOR ONLY)
#  GET /users
# ════════════════════════════════════════════════════════════
@router.get(
    "",
    response_model=List[UserOut],
    dependencies=[Depends(require_role(["ADMIN", "EDITOR"]))]
)
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Fetches paginated list of all users.
    Restricted to users with 'ADMIN' or 'EDITOR' roles.
    """
    return get_users(db, skip=skip, limit=limit)


# ════════════════════════════════════════════════════════════
#  ROUTE 3: Get User by ID (PROTECTED)
#  GET /users/{user_id}
# ════════════════════════════════════════════════════════════
@router.get("/{user_id}", response_model=UserOut)
def get_user_by_user_id(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fetches user details by user ID.
    Regular users can view their own profile; Admins/Editors can view any profile.
    """
    if current_user.role not in ["ADMIN", "EDITOR"] and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Cannot view another user's profile."
        )

    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    return user

# ════════════════════════════════════════════════════════════
#  ROUTE 4: Create User (PROTECTED - Stores created_by & updated_by)
#  POST /users
# ════════════════════════════════════════════════════════════
@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role(["ADMIN"]))])
def admin_create_user(
    user_data: UserAdminCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 👈 Gets logged-in session!
):
    """
    Creates a new user. The logged-in person's ID (current_user.id)
    is automatically saved into created_by and updated_by.
    """
    if get_user_by_email(db, email=user_data.email):
        raise HTTPException(status_code=400, detail="Email already registered.")
    if get_user_by_username(db, username=user_data.username):
        raise HTTPException(status_code=400, detail="Username already taken.")
    hashed_pwd = hash_password(user_data.password)
    user_in = UserCreate(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_pwd,
        role=user_data.role,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        phone_no=user_data.phone_no,
        address=user_data.address,
        created_by=current_user.id,  # 👈 Auto-set from session
        updated_by=current_user.id   # 👈 Auto-set from session
    )
    new_user = create_user(db, user_in=user_in)
    return new_user
# ════════════════════════════════════════════════════════════
#  ROUTE 5: Update User (PROTECTED - Stores updated_by)
#  PUT /users/{user_id}
# ════════════════════════════════════════════════════════════
@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    update_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 👈 Gets logged-in session!
):
    """
    Updates user details. The logged-in person's ID (current_user.id)
    is automatically saved into updated_by.
    """
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    if update_data.email:
        user.email = update_data.email
    if update_data.first_name is not None:
        user.first_name = update_data.first_name
    if update_data.last_name is not None:
        user.last_name = update_data.last_name
    if update_data.phone_no is not None:
        user.phone_no = update_data.phone_no
    if update_data.address is not None:
        user.address = update_data.address
    if update_data.role:
        user.role = update_data.role
    if update_data.is_active is not None:
        user.is_active = update_data.is_active
    # 👈 Auto-set updated_by from session
    user.updated_by = current_user.id
    db.commit()
    db.refresh(user)
    return user
