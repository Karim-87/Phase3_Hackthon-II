from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from app.config import settings

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=5,
    max_overflow=15,
    pool_pre_ping=True,
)
