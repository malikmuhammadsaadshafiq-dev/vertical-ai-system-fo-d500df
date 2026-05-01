"""POST /api/contact — lead / contact-form capture."""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models import LeadRow, ContactRequest, ContactOut

router = APIRouter(tags=["contact"])


@router.post("/contact", response_model=ContactOut, status_code=201)
async def create_lead(body: ContactRequest, db: AsyncSession = Depends(get_db)):
    """Persist a contact / demo-request form submission."""
    lead = LeadRow(
        id=str(uuid.uuid4()),
        email=body.email,
        firm_size=body.firm_size,
        message=body.message,
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return ContactOut(id=lead.id, email=lead.email)
