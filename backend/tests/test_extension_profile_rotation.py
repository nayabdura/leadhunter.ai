import pytest
from app.services.extension_profile_manager import extension_profile_manager
from app.services.extension_contact_hunter import ExtensionContactHunter


def test_extension_profiles_initialization():
    """Verify that profiles are initialized with Gmail accounts and extensions."""
    profiles = extension_profile_manager.list_profiles()
    assert len(profiles) >= 3

    p1 = profiles[0]
    assert "extensions" in p1
    assert "contact_out" in p1["extensions"]
    assert "salessql" in p1["extensions"]
    assert "apollo" in p1["extensions"]


def test_contactout_limit_detection():
    """Verify limit detection for ContactOut banners."""
    content = "<div><p>ContactOut: You have 0 credits remaining. Upgrade your ContactOut plan to view phone.</p></div>"
    check = extension_profile_manager.check_extension_limit("contact_out", content)
    assert check["is_limited"] is True
    assert check["extension"] == "contact_out"


def test_salessql_limit_detection():
    """Verify limit detection for SalesSQL banners."""
    content = "<div><span>SalesSQL limit reached! Please upgrade your SalesSQL plan to continue.</span></div>"
    check = extension_profile_manager.check_extension_limit("salessql", content)
    assert check["is_limited"] is True
    assert check["extension"] == "salessql"


def test_apollo_limit_detection():
    """Verify limit detection for Apollo.io banners."""
    content = "<div class='apollo-banner'><p>You have reached your export limit for this billing cycle.</p></div>"
    check = extension_profile_manager.check_extension_limit("apollo", content)
    assert check["is_limited"] is True
    assert check["extension"] == "apollo"


def test_profile_rotation_cycle():
    """Verify that rotating profiles shifts sequentially from profile 1 to profile 2 to profile 3."""
    extension_profile_manager.set_active_profile("profile_1")
    assert extension_profile_manager.get_active_profile()["id"] == "profile_1"

    # 1. Rotate 1st time -> shifts to profile_2
    res1 = extension_profile_manager.rotate_to_next_profile(reason="ContactOut 0 credits on Profile 1")
    assert res1["active_profile"]["id"] == "profile_2"

    # 2. Rotate 2nd time -> shifts to profile_3
    res2 = extension_profile_manager.rotate_to_next_profile(reason="Apollo limit on Profile 2")
    assert res2["active_profile"]["id"] == "profile_3"

    # 3. Rotate 3rd time -> circular wrap back to profile_1
    res3 = extension_profile_manager.rotate_to_next_profile(reason="SalesSQL limit on Profile 3")
    assert res3["active_profile"]["id"] == "profile_1"


@pytest.mark.asyncio
async def test_extension_contact_hunter_automatic_shift():
    """Verify that ExtensionContactHunter detects an extension limit and automatically shifts profiles."""
    extension_profile_manager.set_active_profile("profile_1")

    result = await ExtensionContactHunter.extract_contacts_with_extensions(
        linkedin_url="https://www.linkedin.com/in/henry-smith-test",
        simulate_limit="contact_out",
    )

    assert result["status"] == "success"
    assert len(result["rotations_triggered"]) == 1
    # Profile should now be rotated to profile_2
    assert result["active_profile"]["id"] == "profile_2"

    # Reset limits for clean state
    extension_profile_manager.reset_all_limits()
    extension_profile_manager.set_active_profile("profile_1")
