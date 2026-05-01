"""Document upload, listing, retrieval, re-analysis, and export routes."""
import io, json, os, uuid
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from models import AnalysisOut, DocumentDetail, DocumentOut, DocumentRow, AnalysisRow, UserRow
from auth import get_current_user
from rate_limit import check_upload_rate_limit
from analyzer import run_analysis
from config import UPLOAD_DIR

router = APIRouter(tags=["documents"])
_ALLOWED = {".pdf", ".docx", ".doc"}


@router.post("", response_model=DocumentOut, status_code=201)
async def upload_document(
    bg: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: UserRow = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in _ALLOWED:
        raise HTTPException(400, f"Unsupported type. Allowed: {_ALLOWED}")
    check_upload_rate_limit(user.id)
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    doc_id = str(uuid.uuid4())
    path = os.path.join(UPLOAD_DIR, f"{doc_id}{ext}")
    with open(path, "wb") as f:
        f.write(await file.read())
    doc = DocumentRow(id=doc_id, user_id=user.id, filename=file.filename, file_path=path)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    bg.add_task(run_analysis, doc_id)
    return _doc_out(doc)


@router.get("", response_model=list[DocumentOut])
async def list_documents(db: AsyncSession = Depends(get_db), user: UserRow = Depends(get_current_user)):
    rows = (await db.execute(
        select(DocumentRow).where(DocumentRow.user_id == user.id)
        .order_by(DocumentRow.uploaded_at.desc())
    )).scalars().all()
    return [_doc_out(d) for d in rows]


@router.get("/{doc_id}", response_model=DocumentDetail)
async def get_document(doc_id: str, db: AsyncSession = Depends(get_db), user: UserRow = Depends(get_current_user)):
    doc = await _fetch_doc(doc_id, user.id, db)
    analysis = await _fetch_analysis(doc_id, db)
    return DocumentDetail(**_doc_out(doc).model_dump(), analysis=analysis)


@router.post("/{doc_id}/analyze", status_code=202)
async def reanalyze(doc_id: str, bg: BackgroundTasks, db: AsyncSession = Depends(get_db), user: UserRow = Depends(get_current_user)):
    await _fetch_doc(doc_id, user.id, db)
    bg.add_task(run_analysis, doc_id)
    return {"message": "Analysis queued", "document_id": doc_id}


@router.get("/{doc_id}/export")
async def export_document(doc_id: str, format: str = "json", db: AsyncSession = Depends(get_db), user: UserRow = Depends(get_current_user)):
    doc = await _fetch_doc(doc_id, user.id, db)
    analysis = await _fetch_analysis(doc_id, db)
    if format == "docx":
        return _build_docx(doc, analysis)
    return JSONResponse({"document": _doc_out(doc).model_dump(mode="json"), "analysis": analysis.model_dump() if analysis else None})


# ── helpers ───────────────────────────────────────────────────────────────────

def _doc_out(d: DocumentRow) -> DocumentOut:
    return DocumentOut(id=d.id, filename=d.filename, status=d.status, doc_type=d.doc_type, uploaded_at=d.uploaded_at)


async def _fetch_doc(doc_id: str, user_id: str, db: AsyncSession) -> DocumentRow:
    r = (await db.execute(select(DocumentRow).where(DocumentRow.id == doc_id, DocumentRow.user_id == user_id))).scalar_one_or_none()
    if not r:
        raise HTTPException(404, "Document not found")
    return r


async def _fetch_analysis(doc_id: str, db: AsyncSession):
    a = (await db.execute(select(AnalysisRow).where(AnalysisRow.document_id == doc_id))).scalar_one_or_none()
    if not a:
        return None
    return AnalysisOut(summary_md=a.summary_md, entities_json=a.entities_json, clauses_json=a.clauses_json, risks_json=a.risks_json, model=a.model, tokens_used=a.tokens_used)


def _build_docx(doc: DocumentRow, analysis) -> StreamingResponse:
    from docx import Document as DocxDoc
    d = DocxDoc()
    d.add_heading(doc.filename, 0)
    if analysis and analysis.summary_md:
        d.add_heading("Summary", 1)
        d.add_paragraph(analysis.summary_md)
    if analysis and analysis.risks_json:
        d.add_heading("Risk Flags", 1)
        for risk in json.loads(analysis.risks_json):
            d.add_paragraph(f"[{risk.get('severity','?').upper()}] {risk.get('description','')}")
    buf = io.BytesIO()
    d.save(buf)
    buf.seek(0)
    fname = f"{os.path.splitext(doc.filename)[0]}_analysis.docx"
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                             headers={"Content-Disposition": f"attachment; filename={fname}"})
