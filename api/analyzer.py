"""Background analysis pipeline: extract → classify → AI → persist."""
import json
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update as sql_update
from models import DocumentRow, AnalysisRow, DocStatus
from extractor import extract_text, detect_doc_type
from llm_client import analyze_document
from database import AsyncSessionLocal


async def run_analysis(document_id: str) -> None:
    """FastAPI BackgroundTask: run full AI pipeline for a document."""
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(DocumentRow).where(DocumentRow.id == document_id))
        doc = result.scalar_one_or_none()
        if not doc:
            return

        # Mark as processing
        await db.execute(
            sql_update(DocumentRow)
            .where(DocumentRow.id == document_id)
            .values(status=DocStatus.PROCESSING)
        )
        await db.commit()

        try:
            text = extract_text(doc.file_path, doc.filename)
            doc_type = detect_doc_type(text)
            result_data = await analyze_document(text)
            data = result_data["data"]

            # Update document status + type
            await db.execute(
                sql_update(DocumentRow)
                .where(DocumentRow.id == document_id)
                .values(status=DocStatus.DONE, doc_type=doc_type)
            )

            # Upsert analysis row
            existing = await db.execute(
                select(AnalysisRow).where(AnalysisRow.document_id == document_id)
            )
            analysis = existing.scalar_one_or_none()
            payload = dict(
                summary_md=data.get("summary", ""),
                entities_json=json.dumps(data.get("entities", {})),
                clauses_json=json.dumps(data.get("clauses", {})),
                risks_json=json.dumps(data.get("risks", [])),
                model=result_data.get("model"),
                tokens_used=result_data.get("tokens"),
                created_at=datetime.utcnow(),
            )
            if analysis:
                for k, v in payload.items():
                    setattr(analysis, k, v)
            else:
                db.add(AnalysisRow(id=str(uuid.uuid4()), document_id=document_id, **payload))

            await db.commit()

        except Exception as e:
            await db.execute(
                sql_update(DocumentRow)
                .where(DocumentRow.id == document_id)
                .values(status=DocStatus.FAILED)
            )
            await db.commit()
            # Log for debugging without crashing the background task
            print(f"[analyzer] FAILED doc={document_id}: {e}")
