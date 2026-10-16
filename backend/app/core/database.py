from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings
from app.core.logger import backend_logger

# Async Engine setup for SQLite
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    connect_args={"check_same_thread": False},
)

# Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Base ORM class for all database models."""

    pass


async def init_db() -> None:
    """Initialize database tables asynchronously."""
    backend_logger.info("Initializing database tables...")

    # Ensure all ORM models are registered
    import app.models.job
    import app.models.lead
    import app.models.search_cache

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        def check_and_add_columns(connection):
            try:
                res = connection.exec_driver_sql("PRAGMA table_info(leads)").fetchall()
                cols = [x[1] for x in res]
                new_cols = [
                    ("email_status", "VARCHAR(50) DEFAULT 'unverified'"),
                    ("smtp_verified", "BOOLEAN DEFAULT NULL"),
                    ("deliverability_score", "FLOAT DEFAULT 75.0"),
                    ("verification_details", "TEXT DEFAULT NULL"),
                    ("decision_makers", "TEXT DEFAULT NULL"),
                    ("company_linkedin", "VARCHAR(512) DEFAULT NULL"),
                    ("crawler_strategy_used", "VARCHAR(100) DEFAULT 'direct_browser'"),
                    ("captcha_detected", "BOOLEAN DEFAULT 0"),
                ]
                for col_name, col_type in new_cols:
                    if col_name not in cols:
                        connection.exec_driver_sql(f"ALTER TABLE leads ADD COLUMN {col_name} {col_type}")
            except Exception as e:
                backend_logger.warning(f"Auto-migration note: {e}")

        await conn.run_sync(check_and_add_columns)

    backend_logger.info("Database tables initialized successfully.")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency provider for FastAPI endpoint database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            backend_logger.error(f"Database session error, rolled back: {e}")
            raise
        finally:
            await session.close()
