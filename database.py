# ─────────────────────────────────────────────────────────────
#  database.py  –  PostgreSQL Database Connection & Engine Setup
# ─────────────────────────────────────────────────────────────
#  PURPOSE:
#    Sets up connection pooling, SQLAlchemy engine, Session maker,
#    and declarative base class for database models.
# ─────────────────────────────────────────────────────────────

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

# ── Step 1: Create SQLAlchemy Engine with Connection Pooling ──
# pool_pre_ping=True checks connection health before issuing queries
# pool_size=10 maintains up to 10 persistent DB connections
# max_overflow=20 allows temporary spikes of up to 20 additional connections
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# ── Step 2: Session Factory (SessionLocal) ───────────────────
# autocommit=False ensures transactions are explicitly committed
# autoflush=False prevents automatic flushing before queries
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ── Step 3: Base Class for ORM Models ─────────────────────────
# Base class inherited by all database table models
Base = declarative_base()
