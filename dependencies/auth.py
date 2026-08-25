# ─────────────────────────────────────────────────────────────
#  dependencies/auth.py  –  Authentication & RBAC Route Guards
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Provides get_current_user dependency for protected routes using HTTPBearer
#    (enables a clean "Paste Token" box in Swagger UI),
#    and require_role higher-order dependency for Role-Based Access Control.
# ─────────────────────────────────────────────────────────────

from typing import List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from dependencies.db import get_db
from models.user import User
from security import decode_token
from crud.user import get_user_by_id

# HTTPBearer scheme provides a simple Bearer Token input box in Swagger UI
security_scheme = HTTPBearer()


def get_current_user(
    auth: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency that extracts the JWT Access Token from the Authorization header,
    decodes user identity from 'sub' claim, and validates active user in database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials. Invalid or expired token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Extract token string from HTTPAuthorizationCredentials header
    token = auth.credentials

    # Step 1: Decode JWT token
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    # Step 2: Ensure token type is 'access'
    token_type = payload.get("type")
    if token_type != "access":
        raise credentials_exception

    # Step 3: Extract subject (user_id as string) from claim
    subject = payload.get("sub")
    if subject is None:
        raise credentials_exception

    try:
        user_id = int(subject)
    except ValueError:
        raise credentials_exception

    # Step 4: Fetch user from database
    user = get_user_by_id(db, user_id=user_id)
    if user is None:
        raise credentials_exception

    # Step 5: Verify account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive account. Please contact support."
        )

    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Ensures current user is active.
    """
    return current_user


def require_role(allowed_roles: List[str]):
    """
    Role-Based Access Control (RBAC) Dependency Factory.
    Enforces that current user's role exists in allowed_roles list.

    Usage:
        @router.get("/admin-only", dependencies=[Depends(require_role(["ADMIN"]))])
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Role '{current_user.role}' is not authorized."
            )
        return current_user

    return role_checker