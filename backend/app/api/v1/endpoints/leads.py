from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.api.dependencies import get_database_session
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadResponse, LeadUpdate
from app.validators.email_validator import EmailValidator

router = APIRouter()


class EmailVerificationRequest(BaseModel):
    email: str
    check_smtp: bool = False


class EmailVerificationResponse(BaseModel):
    is_valid: bool
    email: str
    domain: Optional[str] = None
    is_role_account: bool = False
    mx_exists: bool = False
    mx_records: List[str] = []
    mail_provider: Optional[str] = None
    status: str
    deliverability_score: float
    smtp_checked: bool = False
    smtp_details: Optional[Dict[str, Any]] = None
    reason: str


@router.post("/verify-email", response_model=EmailVerificationResponse)
async def verify_single_email(req: EmailVerificationRequest):
    """Test and verify any email address with live DNS MX lookup, syntax check,

    disposable provider detection, and optional SMTP handshake.
    """
    if not req.email or not req.email.strip():
        raise HTTPException(status_code=400, detail="Email cannot be empty")

    res = EmailValidator.validate_email(
        req.email.strip(), check_mx=True, check_smtp=req.check_smtp
    )
    return res


@router.post("/{lead_id}/verify", response_model=LeadResponse)
async def verify_lead_email(
    lead_id: int,
    check_smtp: bool = Query(False, description="Attempt SMTP handshake verification"),
    db: AsyncSession = Depends(get_database_session),
):
    """Run live email deliverability verification on a specific lead and persist results."""
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    target_email = lead.primary_email or lead.email
    if not target_email:
        raise HTTPException(status_code=400, detail="Lead does not have an email address to verify")

    res = EmailValidator.validate_email(target_email, check_mx=True, check_smtp=check_smtp)

    lead.mx_record_exists = res.get("mx_exists", False)
    lead.email_status = res.get("status", "unverified")
    lead.deliverability_score = res.get("deliverability_score", 50.0)
    lead.smtp_verified = res.get("smtp_details", {}).get("deliverable") if res.get("smtp_checked") else None
    lead.verification_details = {
        "mx_records": res.get("mx_records", []),
        "mail_provider": res.get("mail_provider"),
        "is_role_account": res.get("is_role_account", False),
        "reason": res.get("reason"),
        "smtp_details": res.get("smtp_details"),
    }

    if res["is_valid"] and not lead.email:
        lead.email = res["email"]

    await db.commit()
    await db.refresh(lead)
    return lead


@router.post("/batch-verify")
async def batch_verify_leads(
    db: AsyncSession = Depends(get_database_session),
):
    """Verify all leads in database that have an email and are currently unverified."""
    query = select(Lead).where(
        (Lead.email.isnot(None) | Lead.primary_email.isnot(None))
    )
    res = await db.execute(query)
    leads = res.scalars().all()

    verified_count = 0
    for lead in leads:
        target_email = lead.primary_email or lead.email
        if target_email:
            v_res = EmailValidator.validate_email(target_email, check_mx=True, check_smtp=False)
            lead.mx_record_exists = v_res.get("mx_exists", False)
            lead.email_status = v_res.get("status", "unverified")
            lead.deliverability_score = v_res.get("deliverability_score", 50.0)
            lead.verification_details = {
                "mx_records": v_res.get("mx_records", []),
                "mail_provider": v_res.get("mail_provider"),
                "is_role_account": v_res.get("is_role_account", False),
                "reason": v_res.get("reason"),
            }
            verified_count += 1

    await db.commit()
    return {"message": f"Successfully verified {verified_count} leads", "verified_count": verified_count}


@router.delete("/{lead_id}", status_code=status.HTTP_200_OK)
async def delete_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_database_session),
):
    """Delete a single lead by ID."""
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    await db.delete(lead)
    await db.commit()
    return {"message": f"Lead {lead_id} deleted successfully"}


@router.delete("/", status_code=status.HTTP_200_OK)
async def clear_all_leads(
    job_id: Optional[int] = Query(None, description="Optional job ID to delete leads for"),
    db: AsyncSession = Depends(get_database_session),
):
    """Clear all leads or delete leads for a specific job ID."""
    if job_id:
        res = await db.execute(delete(Lead).where(Lead.job_id == job_id))
    else:
        res = await db.execute(delete(Lead))
    await db.commit()
    return {"message": f"Deleted {res.rowcount} leads successfully"}


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_in: LeadCreate,
    db: AsyncSession = Depends(get_database_session),
):
    """Create a new lead entry."""
    lead = Lead(**lead_in.model_dump())
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead


@router.get("/", response_model=List[LeadResponse])
async def list_leads(
    db: AsyncSession = Depends(get_database_session),
    skip: int = 0,
    limit: int = 200,
    search: Optional[str] = Query(None, description="Search company name, email, or website"),
    status_filter: Optional[str] = Query(None, description="Filter by email_status (verified, role_account, invalid)"),
):
    """List all leads with optional search and status filter."""
    query = select(Lead)
    if search:
        pattern = f"%{search}%"
        query = query.where(
            (Lead.company_name.ilike(pattern))
            | (Lead.email.ilike(pattern))
            | (Lead.website.ilike(pattern))
        )
    if status_filter:
        query = query.where(Lead.email_status == status_filter)

    query = query.order_by(Lead.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_database_session),
):
    """Get lead details by ID."""
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead
