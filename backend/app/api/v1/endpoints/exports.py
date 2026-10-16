from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.dependencies import get_database_session
from app.models.lead import Lead
from app.services.export_service import ExportService

router = APIRouter()


@router.get("/csv")
async def export_leads_csv(
    db: AsyncSession = Depends(get_database_session),
):
    """Download standard CSV file of all extracted leads."""
    result = await db.execute(select(Lead).order_by(Lead.created_at.desc()))
    leads = result.scalars().all()
    csv_content = ExportService.export_to_csv(leads)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="leadhunter_leads.csv"'},
    )


@router.get("/outreach")
async def export_leads_outreach_csv(
    db: AsyncSession = Depends(get_database_session),
):
    """Download CSV pre-formatted for Outreach / Instantly / Smartlead cold email platforms."""
    result = await db.execute(select(Lead).order_by(Lead.created_at.desc()))
    leads = result.scalars().all()
    csv_content = ExportService.export_to_outreach_csv(leads)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="leadhunter_outreach_import.csv"'},
    )


@router.get("/json")
async def export_leads_json(
    db: AsyncSession = Depends(get_database_session),
):
    """Download JSON file of all extracted leads."""
    result = await db.execute(select(Lead).order_by(Lead.created_at.desc()))
    leads = result.scalars().all()
    json_content = ExportService.export_to_json(leads)

    return Response(
        content=json_content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="leadhunter_leads.json"'},
    )
