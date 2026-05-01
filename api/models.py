import uuid
from datetime import datetime
from enum import Enum
from typing import Optional
from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey
from sqlalchemy.orm import DeclarativeBase
from pydantic import BaseModel


class Base(DeclarativeBase):
    pass


class DocStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    DONE = "DONE"
    FAILED = "FAILED"


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.utcnow()


# ── ORM models ────────────────────────────────────────────────────────────────

class UserRow(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    firm_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=_now)


class DocumentRow(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    status = Column(String, default=DocStatus.PENDING)
    doc_type = Column(String, nullable=True)
    uploaded_at = Column(DateTime, default=_now)


class AnalysisRow(Base):
    __tablename__ = "analyses"
    id = Column(String, primary_key=True, default=_uuid)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    summary_md = Column(Text, nullable=True)
    entities_json = Column(Text, nullable=True)
    clauses_json = Column(Text, nullable=True)
    risks_json = Column(Text, nullable=True)
    model = Column(String, nullable=True)
    tokens_used = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=_now)


class LeadRow(Base):
    __tablename__ = "leads"
    id = Column(String, primary_key=True, default=_uuid)
    email = Column(String, nullable=False)
    firm_size = Column(String, nullable=True)
    message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_now)


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    firm_name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DocumentOut(BaseModel):
    id: str
    filename: str
    status: str
    doc_type: Optional[str]
    uploaded_at: datetime


class AnalysisOut(BaseModel):
    summary_md: Optional[str]
    entities_json: Optional[str]
    clauses_json: Optional[str]
    risks_json: Optional[str]
    model: Optional[str]
    tokens_used: Optional[int]


class DocumentDetail(DocumentOut):
    analysis: Optional[AnalysisOut] = None


class ContactRequest(BaseModel):
    email: str
    firm_size: Optional[str] = None
    message: Optional[str] = None


class ContactOut(BaseModel):
    id: str
    email: str
    message: str = "Thank you! We'll be in touch."
