# ─────────────────────────────────────────────────────────────
#  dependencies/db.py  –  Database Session Dependency Injection
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Provides get_db() dependency for FastAPI route handlers.
#    Opens a database session for each request and guarantees cleanup/closure.
# ─────────────────────────────────────────────────────────────

from typing import Generator
from sqlalchemy.orm import Session
from database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Database Session Dependency Generator.
    Yields a SessionLocal instance and ensures it is closed in the finally block.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
