import pytest
from app.services.search_cache import SearchCacheService
from app.services.bulk_search_runner import BulkSearchRunner
from app.validators import URLFilter


@pytest.mark.asyncio
async def test_search_cache_save_and_retrieve():
    """Test saving and retrieving URLs from search cache."""
    kw = "Pytest Cache Test Keyword"
    test_urls = ["https://example-test-1.com", "https://example-test-2.com"]

    await SearchCacheService.save_cached_urls(kw, "google_maps", test_urls)
    hit = await SearchCacheService.get_cached_urls(kw, bypass_cache=False)

    assert hit is not None
    assert hit["cache_hit"] is True
    assert hit["urls"] == test_urls

    # Test bypass cache flag
    bypass = await SearchCacheService.get_cached_urls(kw, bypass_cache=True)
    assert bypass is None

    # Test clearing cache
    deleted = await SearchCacheService.clear_cache(kw)
    assert deleted >= 1
    cleared = await SearchCacheService.get_cached_urls(kw, bypass_cache=False)
    assert cleared is None


def test_keyword_variations_generation():
    """Test dynamic query variations generation."""
    variations = BulkSearchRunner.generate_keyword_variations("Roofing", "Houston", "USA")
    assert len(variations) >= 6
    assert any("Houston" in v for v in variations)
    assert any("Roofing" in v or "roofing" in v for v in variations)


def test_url_filter_directories_rejection():
    """Test that directories and social sites are properly rejected."""
    bad_urls = [
        "https://www.yelp.com/biz/roofing-houston",
        "https://www.angi.com/companylist/houston/roofing.htm",
        "https://www.facebook.com/roofershouston",
        "https://www.bbb.org/us/tx/houston/profile/roofing",
    ]
    for url in bad_urls:
        res = URLFilter.evaluate_url(url)
        assert res["is_acceptable"] is False, f"Expected {url} to be rejected"

    good_url = "https://www.bakersroofinghouston.com"
    res_good = URLFilter.evaluate_url(good_url)
    assert res_good["is_acceptable"] is True
