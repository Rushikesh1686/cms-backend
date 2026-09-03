# ─────────────────────────────────────────────────────────────
#  routers/auth.py  –  Authentication API Endpoints
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    API Endpoints for User Registration, Login, Token Refresh, and Logout.
#    Supports Rate-Limiting, Password Hashing, Access Tokens, and Refresh Tokens.
# ─────────────────────────────────────────────────────────────

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from config import settings
from dependencies.db import get_db
from dependencies.auth import get_current_user
from schemas.auth import LoginIn, TokenResponse, RefreshTokenIn
from schemas.user import UserOut, UserCreate
from models.user import User
from crud.user import get_user_by_username, get_user_by_id
from security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token
)

# Initialize router with prefix /auth
router = APIRouter(prefix="/auth", tags=["Authentication"])

# Initialize Rate Limiter for auth routes
limiter = Limiter(key_func=get_remote_address)


# ════════════════════════════════════════════════════════════
#  ROUTE 1: Login User
#  POST /auth/login
# ════════════════════════════════════════════════════════════
@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")  # Rate limit: max 5 login attempts per minute per IP
def login(
    request: Request,
    credentials: LoginIn,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Authenticates user credentials.
    Generates short-lived Access Token and long-lived Refresh Token.
    Sets refresh token in an HttpOnly secure cookie.
    """
    # Step 1: Query user by username
    user = get_user_by_username(db, username=credentials.username)

    # Generic error message to prevent user enumeration
    invalid_credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Step 2: Verify user exists and password hash matches
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise invalid_credentials_exc

    # Step 3: Verify account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is deactivated. Contact support."
        )

    # Step 4: Generate JWT Tokens (sub = user.id as string)
    token_data = {"sub": str(user.id)}
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)

    # Step 5: Set Refresh Token in HttpOnly cookie for production security
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        samesite="lax",
        secure=False  # Set True in production with HTTPS
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ════════════════════════════════════════════════════════════
#  ROUTE 3: Refresh Access Token
#  POST /auth/refresh
# ════════════════════════════════════════════════════════════
@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    refresh_data: RefreshTokenIn,
    db: Session = Depends(get_db)
):
    """
    Verifies valid Refresh Token and issues a new Access Token.
    """
    payload = decode_token(refresh_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token."
        )

    subject = payload.get("sub")
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims."
        )

    user = get_user_by_id(db, user_id=int(subject))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer active."
        )

    # Issue new access token
    new_access_token = create_access_token(data={"sub": str(user.id)})

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=refresh_data.refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ════════════════════════════════════════════════════════════
#  ROUTE 4: Logout User
#  POST /auth/logout
# ════════════════════════════════════════════════════════════
@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(
    response: Response,
    current_user: User = Depends(get_current_user)
):
    """
    Logs out current authenticated user by clearing refresh_token cookie.
    """
    response.delete_cookie("refresh_token")
    return {"message": "Successfully logged out."}
