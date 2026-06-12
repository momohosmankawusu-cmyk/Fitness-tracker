"""
Database configuration and session management.
Uses SQLAlchemy ORM with PostgreSQL.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from config import settings


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


# Synchronous engine for migrations and some operations
engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Dependency injection for database session.
    Yields a database session for each request.
    
    Example:
        async def create_user(user: UserCreate, db: Session = Depends(get_db)):
            db_user = User(**user.dict())
            db.add(db_user)
            db.commit()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def drop_db():
    """Drop all database tables (use with caution)."""
    Base.metadata.drop_all(bind=engine)
