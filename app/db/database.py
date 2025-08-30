from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# Create an asynchronous engine using the database URL from settings
engine = create_async_engine(settings.database_url, echo=True)

# Create a factory for asynchronous sessions
AsyncSessionLocal = async_sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine,
    class_=AsyncSession
)

# This is the "master blueprint" for your database models
Base = declarative_base()


# This is the corrected asynchronous dependency function
async def get_db() -> AsyncSession:
    """
    Dependency function that yields an SQLAlchemy async session.
    """
    async with AsyncSessionLocal() as session:
        yield session