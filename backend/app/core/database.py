# core/database.py
# Database connection setup using SQLAlchemy (async version)
# 
# SQLAlchemy = Python ORM (Object Relational Mapper)
# ORM means: instead of writing SQL, you write Python classes
# SQLAlchemy converts Python to SQL automatically
#
# async = non-blocking database calls
# When DB query runs, Python can handle other requests
# This is crucial for performance with AI calls that take 10-30s

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


# Engine = the database connection pool
# echo=True means: print all SQL queries (great for learning/debugging)
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    # For SQLite: check_same_thread=False needed for async
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# SessionFactory = creates database sessions
# A session = a unit of work with the database
# expire_on_commit=False means: keep objects accessible after commit
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base = parent class for all our database models
# When you define class Customer(Base), SQLAlchemy knows to
# create a 'customers' table for it
class Base(DeclarativeBase):
    pass


# Dependency injection for FastAPI
# FastAPI calls this function and injects the session into route handlers
# yield = give the session to the route, then cleanup when done
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
