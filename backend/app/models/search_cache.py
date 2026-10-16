import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from app.core.database import Base


class SearchCache(Base):
    """SQLite ORM model caching keyword search engine results to prevent repeated search queries during testing."""

    __tablename__ = "search_cache"

    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(255), unique=True, index=True, nullable=False)
    provider_used = Column(String(50), nullable=False)
    urls_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
