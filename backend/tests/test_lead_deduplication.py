import pytest
from app.core.database import AsyncSessionLocal, init_db
from app.models.lead import Lead
from app.validators.duplicate_checker import DuplicateChecker


@pytest.mark.asyncio
async def test_duplicate_checker_email_and_website():
    """Test duplicate detection by email and website domain."""
    await init_db()

    async with AsyncSessionLocal() as db:
        # Check nonexistent
        res_nonexistent = await DuplicateChecker.is_duplicate(
            db, email="unique_test_email_999@test.com", website="https://unique-test-website-999.com"
        )
        assert res_nonexistent["is_duplicate"] is False

        # Add a lead
        test_lead = Lead(
            company_name="Deduplication Test Co",
            website="https://dedup-test-site.com",
            email="owner@dedup-test-site.com",
            primary_email="owner@dedup-test-site.com",
        )
        db.add(test_lead)
        await db.commit()
        await db.refresh(test_lead)

        # Check duplicate by email
        res_email = await DuplicateChecker.is_duplicate(db, email="owner@dedup-test-site.com")
        assert res_email["is_duplicate"] is True
        assert res_email["matched_by"] == "email"

        # Check duplicate by website
        res_site = await DuplicateChecker.is_duplicate(db, website="https://dedup-test-site.com")
        assert res_site["is_duplicate"] is True
        assert res_site["matched_by"] == "website"

        # Clean up
        await db.delete(test_lead)
        await db.commit()
