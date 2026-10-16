from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from app.services.extension_profile_manager import extension_profile_manager
from app.services.extension_contact_hunter import ExtensionContactHunter

router = APIRouter()


class SelectProfileRequest(BaseModel):
    profile_id: str


class RotateProfileRequest(BaseModel):
    reason: Optional[str] = "Manual user rotation"


class TestHunterRequest(BaseModel):
    linkedin_url: str
    simulate_limit: Optional[str] = None  # e.g. "contact_out", "salessql", "apollo"
    sample_page_html: Optional[str] = None


@router.get("/profiles")
async def get_profiles():
    """Retrieve all configured Chrome session profiles, Gmail accounts, and extension credit statuses."""
    profiles = extension_profile_manager.list_profiles()
    active_profile = extension_profile_manager.get_active_profile()
    return {
        "active_profile_id": active_profile["id"],
        "active_profile_name": active_profile["name"],
        "active_account_email": active_profile["account_email"],
        "profiles": profiles,
    }


@router.post("/select-profile")
async def select_profile(req: SelectProfileRequest):
    """Set the active Chrome profile."""
    ok = extension_profile_manager.set_active_profile(req.profile_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {
        "message": f"Switched to profile {req.profile_id}",
        "active_profile": extension_profile_manager.get_active_profile(),
    }


@router.post("/rotate")
async def rotate_profile(req: RotateProfileRequest):
    """Shift to the next Chrome profile in the pool (e.g. when an extension hits its limit)."""
    result = extension_profile_manager.rotate_to_next_profile(reason=req.reason or "Quota reached")
    return {
        "message": "Successfully rotated to next Chrome profile",
        "rotation": result,
    }


@router.post("/reset-limits")
async def reset_limits():
    """Reset extension credit quotas across all Chrome profiles to 'ready'."""
    extension_profile_manager.reset_all_limits()
    return {
        "message": "Extension credit limits reset across all Chrome profiles.",
        "profiles": extension_profile_manager.list_profiles(),
    }


@router.post("/test-extract")
async def test_extension_extraction(req: TestHunterRequest):
    """Test contact extraction with ContactOut, SalesSQL, and Apollo.io extensions,
    verifying automatic profile shifting when limits are encountered.
    """
    if not req.linkedin_url:
        raise HTTPException(status_code=400, detail="LinkedIn URL is required")

    result = await ExtensionContactHunter.extract_contacts_with_extensions(
        linkedin_url=req.linkedin_url,
        page_html=req.sample_page_html,
        simulate_limit=req.simulate_limit,
    )
    return result
