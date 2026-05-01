"""Text extraction from PDF and DOCX files."""
import os


def extract_pdf(path: str) -> str:
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages[:50]]
        return "\n".join(pages).strip()
    except Exception as e:
        return f"[PDF extraction error: {e}]"


def extract_docx(path: str) -> str:
    try:
        from docx import Document
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs).strip()
    except Exception as e:
        return f"[DOCX extraction error: {e}]"


def extract_text(path: str, filename: str) -> str:
    """Auto-detect file type and return extracted plain text."""
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext in (".docx", ".doc"):
        return extract_docx(path)
    # Fallback: plain text
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return f"[Unsupported file: {ext} — {e}]"


def detect_doc_type(text: str) -> str:
    """Heuristic document type classification from extracted text."""
    t = text.lower()
    if "non-disclosure" in t or "confidential" in t:
        return "NDA"
    if "employment" in t or "employee" in t:
        return "Employment Contract"
    if "service agreement" in t or "statement of work" in t:
        return "Service Agreement"
    if "lease" in t or "landlord" in t or "tenant" in t:
        return "Lease Agreement"
    if "purchase" in t or "sale of" in t or "buyer" in t:
        return "Purchase Agreement"
    return "Legal Document"
