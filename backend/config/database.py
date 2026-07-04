"""
Database Configuration
SQLAlchemy async engine setup
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from config.settings import settings

# Convert postgres:// to postgresql+asyncpg://
DATABASE_URL = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# Create engine arguments
engine_args = {
    "echo": settings.ENVIRONMENT == "development",
    "pool_pre_ping": True,
}

if settings.ENVIRONMENT == "test":
    engine_args["poolclass"] = NullPool
else:
    engine_args["pool_size"] = 10
    engine_args["max_overflow"] = 20

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    **engine_args
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Create base class for models
Base = declarative_base()


# Dependency to get database session
async def get_db():
    """Get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
