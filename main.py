# ─────────────────────────────────────────────────────────────
#  main.py  –  Application Entry Point
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Main entry point of the FastAPI application.
#    Initializes FastAPI instance, attaches CORS middleware, rate limiters,
#    creates database tables, and registers API routers.
# ─────────────────────────────────────────────────────────────

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from config import settings
from database import Base, engine
from routers.auth import router as auth_router, limiter
from routers.users import router as users_router
from routers.item import router as items_router
from routers.vendors import router as vendors_router
from routers.outward import router as outwards_router
from routers.inward import router as inwards_router

# ── Step 1: Create Database Tables ───────────────────────────
# Reads model definitions (User) and creates tables in PostgreSQL if they do not exist
Base.metadata.create_all(bind=engine)

# ── Step 2: Initialize FastAPI App ────────────────────────────
app = FastAPI(
    title="CMS Authentication API",
    description="Production-Grade FastAPI User Authentication API with JWT Access/Refresh tokens, RBAC, and Rate Limiting",
    version="2.0.0"
)

# ── Step 3: Attach Rate Limiter ──────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Step 4: Configure CORS Middleware ─────────────────────────
origins = [origin.strip() for origin in settings.ALLOWED_ORIGINS.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Step 5: Register Routers ──────────────────────────────────
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(items_router)
app.include_router(vendors_router)
app.include_router(outwards_router)
app.include_router(inwards_router)


# ── Step 6: Health Check Endpoint ────────────────────────────
@app.get("/", tags=["Health Check"])
def root():
    """
    Root endpoint verifying API operational status.
    """
    return {
        "status": "online",
        "service": "CMS User Authentication API",
        "documentation": "/docs"
    }
