"""Test suite for document upload: file type validation and size limits."""
import pytest
from httpx import AsyncClient
from io import BytesIO
import json
from unittest.mock import AsyncMock, patch


@pytest.fixture
async def client(app, authenticated_headers):
    """Test client with authentication."""
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c


@pytest.fixture
async def authenticated_headers(client, db_session):
    """Get valid JWT token for tests."""
    email = "lawyer@legal.com"
    gen_resp = await client.post(
        "/api/auth/magic-link",
        json={"email": email}
    )
    token = gen_resp.json()["token"]
    
    validate_resp = await client.post(
        "/api/auth/validate-magic-link",
        json={"token": token}
    )
    jwt = validate_resp.json()["jwt"]
    
    return {"Authorization": f"Bearer {jwt}"}


def create_file(filename, content, content_type):
    """Helper to create test files."""
    return (filename, BytesIO(content), content_type)


class TestUploadFileTypes:
    """File type acceptance and rejection tests."""

    async def test_upload_pdf_accepted(self, client, authenticated_headers):
        """Test that PDF files are accepted."""
        pdf_content = b"%PDF-1.4\n%PDF content here"
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("contract.pdf", pdf_content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "contract.pdf"
        assert data["status"] == "PENDING"

    async def test_upload_docx_accepted(self, client, authenticated_headers):
        """Test that DOCX files are accepted."""
        docx_content = (
            b"PK\x03\x04"  # ZIP magic number (DOCX is ZIP)
            b"\x14\x00\x06\x00\x08\x00"
            + b"\x00" * 100  # Minimal DOCX structure
        )
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.docx", docx_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            headers=authenticated_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "document.docx"

    async def test_upload_exe_rejected(self, client, authenticated_headers):
        """Test that executable files are rejected."""
        exe_content = b"MZ\x90\x00"  # PE executable header
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("malware.exe", exe_content, "application/x-msdownload")},
            headers=authenticated_headers
        )
        assert response.status_code == 400
        assert "not allowed" in response.json()["detail"].lower()

    async def test_upload_txt_rejected(self, client, authenticated_headers):
        """Test that TXT files are rejected."""
        txt_content = b"This is a text file"
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.txt", txt_content, "text/plain")},
            headers=authenticated_headers
        )
        assert response.status_code == 400

    async def test_upload_zip_rejected(self, client, authenticated_headers):
        """Test that ZIP files (not DOCX) are rejected."""
        zip_content = b"PK\x03\x04" + b"\x00" * 100
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("archive.zip", zip_content, "application/zip")},
            headers=authenticated_headers
        )
        assert response.status_code == 400

    async def test_upload_jpg_rejected(self, client, authenticated_headers):
        """Test that image files are rejected."""
        jpg_content = b"\xff\xd8\xff\xe0" + b"\x00" * 100
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("image.jpg", jpg_content, "image/jpeg")},
            headers=authenticated_headers
        )
        assert response.status_code == 400


class TestUploadSizeLimit:
    """Upload size limit enforcement tests."""

    async def test_upload_within_limit(self, client, authenticated_headers):
        """Test upload under 10MB limit is accepted."""
        content = b"X" * (5 * 1024 * 1024)  # 5MB
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 200

    async def test_upload_at_limit(self, client, authenticated_headers):
        """Test upload at exactly 10MB limit is accepted."""
        content = b"X" * (10 * 1024 * 1024)  # 10MB
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 200

    async def test_upload_exceeds_limit(self, client, authenticated_headers):
        """Test upload over 10MB limit is rejected."""
        content = b"X" * (10 * 1024 * 1024 + 1)  # 10MB + 1 byte
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 413
        assert "too large" in response.json()["detail"].lower()

    async def test_upload_very_large_file(self, client, authenticated_headers):
        """Test very large file is rejected."""
        content = b"X" * (100 * 1024 * 1024)  # 100MB
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 413

    async def test_upload_empty_file(self, client, authenticated_headers):
        """Test empty file is rejected."""
        content = b""
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", content, "application/pdf")},
            headers=authenticated_headers
        )
        assert response.status_code == 400


class TestUploadUnauthenticated:
    """Unauthenticated upload rejection tests."""

    async def test_upload_no_auth(self, client):
        """Test upload without authentication is rejected."""
        pdf_content = b"%PDF-1.4"
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", pdf_content, "application/pdf")}
        )
        assert response.status_code == 401

    async def test_upload_invalid_auth(self, client):
        """Test upload with invalid auth is rejected."""
        pdf_content = b"%PDF-1.4"
        
        response = await client.post(
            "/api/documents/upload",
            files={"file": create_file("document.pdf", pdf_content, "application/pdf")},
            headers={"Authorization": "Bearer invalid"}
        )
        assert response.status_code == 401
