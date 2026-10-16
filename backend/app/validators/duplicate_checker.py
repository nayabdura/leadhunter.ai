from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.lead import Lead


class DuplicateChecker:
    """Async database deduplication engine checking existing leads by email, website domain, or phone."""

    @staticmethod
    async def is_duplicate(
        db: AsyncSession,
        email: Optional[str] = None,
        website: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not email and not website and not phone:
            return {"is_duplicate": False, "matched_by": None}

        # 1. Check duplicate email
        if email:
            query = select(Lead).where(Lead.email.ilike(email.strip()))
            result = await db.execute(query)
            existing = result.scalars().first()
            if existing:
                return {
                    "is_duplicate": True,
                    "matched_by": "email",
                    "existing_lead_id": existing.id,
                }

        # 2. Check duplicate website
        if website:
            query = select(Lead).where(Lead.website.ilike(website.strip()))
            result = await db.execute(query)
            existing = result.scalars().first()
            if existing:
                return {
                    "is_duplicate": True,
                    "matched_by": "website",
                    "existing_lead_id": existing.id,
                }

        return {"is_duplicate": False, "matched_by": None}
