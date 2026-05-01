"""POST /api/auth/login — magic-link style auth (email → JWT)."""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from models import UserRow, LoginRequest, TokenResponse
from auth import create_access_token

router = APIRouter(tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Magic-link style login: supply an email (+ optional firm name) and receive
    a signed JWT immediately.  In production this would send an email with the
    link instead of returning the token directly.
    """
    result = await db.execute(select(UserRow).where(UserRow.email == body.email))
    user = result.scalar_one_or_none()

    if user is None:
        # First time — create the user
        user = UserRow(id=str(uuid.uuid4()), email=body.email, firm_name=body.firm_name)
        db.add(user)
        await db.commit()
        await db.refresh(user)
    elif body.firm_name and not user.firm_name:
        # Enrich existing user record
        user.firm_name = body.firm_name
        await db.commit()

    return TokenResponse(access_token=create_access_token(user.id))
