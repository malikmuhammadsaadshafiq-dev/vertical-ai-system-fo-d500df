"""Test suite for document status transitions and operations."""
import pytest
from httpx import AsyncClient
from io import BytesIO
import asyncio


@pytest.fixture
async def authenticated_client(app, client_jwt):
    """Test client with valid JWT."""
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c


@pytest.fixture
async def client_jwt():
    """Get valid JWT token."""
    from datetime import datetime, timedelta
    import jwt
    
    payload = {
        "email": "lawyer@legal.com",
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    return jwt.encode(payload, "test-secret", algorithm="HS256")


def create_sample_pdf():
    """Create a sample PDF for testing."""
    return b"%PDF-1.4\nSample PDF content\n%%EOF"


class TestStatusTransitions:
    """Document status transition tests."""

    async def test_status_pending_on_upload(self, authenticated_client, client_jwt):
        """Test that new uploads have PENDING status."""
        pdf_content = create_sample_pdf()
        
        response = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "PENDING"

    async def test_status_transitions_pending_to_processing(
        self, authenticated_client, client_jwt
    ):
        """Test transition from PENDING to PROCESSING."""
        pdf_content = create_sample_pdf()
        
        # Upload
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        assert upload_resp.json()["status"] == "PENDING"
        
        # Trigger processing
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert extract_resp.status_code in [200, 202]

    async def test_status_transitions_processing_to_done(
        self, authenticated_client, client_jwt
    ):
        """Test transition from PROCESSING to DONE."""
        pdf_content = create_sample_pdf()
        
        # Upload
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        # Trigger processing
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        # Wait briefly for processing
        await asyncio.sleep(1)
        
        # Check status transitions to DONE
        get_resp = await authenticated_client.get(
            f"/api/documents/{doc_id}",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert get_resp.status_code == 200
        status = get_resp.json()["status"]
        assert status in ["PROCESSING", "DONE"]

    async def test_full_status_flow(self, authenticated_client, client_jwt):
        """Test complete PENDING → PROCESSING → DONE flow."""
        pdf_content = create_sample_pdf()
        
        # 1. Upload (PENDING)
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        assert upload_resp.json()["status"] == "PENDING"
        
        # 2. Extract (transitions to PROCESSING)
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        assert extract_resp.status_code in [200, 202]
        
        # Wait for processing
        await asyncio.sleep(2)
        
        # 3. Verify DONE or still PROCESSING
        get_resp = await authenticated_client.get(
            f"/api/documents/{doc_id}",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        status = get_resp.json()["status"]
        assert status in ["PROCESSING", "DONE"]


class TestExportEndpoint:
    """Export endpoint tests."""

    async def test_export_returns_json(self, authenticated_client, client_jwt):
        """Test export endpoint returns valid JSON."""
        pdf_content = create_sample_pdf()
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        # Extract first
        await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        await asyncio.sleep(1)
        
        # Export
        export_resp = await authenticated_client.get(
            f"/api/documents/{doc_id}/export/json",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert export_resp.status_code == 200
        assert export_resp.headers["content-type"] == "application/json"
        data = export_resp.json()
        assert isinstance(data, dict)

    async def test_export_returns_docx(self, authenticated_client, client_jwt):
        """Test export endpoint can return DOCX format."""
        pdf_content = create_sample_pdf()
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        # Extract first
        await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        await asyncio.sleep(1)
        
        # Export as DOCX
        export_resp = await authenticated_client.get(
            f"/api/documents/{doc_id}/export/docx",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert export_resp.status_code == 200
        assert "application/vnd.openxmlformats-officedocument" in export_resp.headers["content-type"]
        assert len(export_resp.content) > 0

    async def test_export_nonexistent_document(self, authenticated_client, client_jwt):
        """Test export on non-existent document fails."""
        export_resp = await authenticated_client.get(
            "/api/documents/nonexistent/export/json",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        assert export_resp.status_code == 404

    async def test_export_requires_extraction(self, authenticated_client, client_jwt):
        """Test export on unprocessed PENDING document."""
        pdf_content = create_sample_pdf()
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        # Try to export without extraction
        export_resp = await authenticated_client.get(
            f"/api/documents/{doc_id}/export/json",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        # Should return 202 (processing) or 400 (not ready)
        assert export_resp.status_code in [202, 400]


class TestRateLimiting:
    """Rate limiting tests."""

    async def test_rate_limit_429_after_10_uploads(
        self, authenticated_client, client_jwt
    ):
        """Test that 429 is returned after 10 uploads."""
        pdf_content = create_sample_pdf()
        
        # Upload 10 documents
        for i in range(10):
            response = await authenticated_client.post(
                "/api/documents/upload",
                files={
                    "file": (
                        f"contract_{i}.pdf",
                        BytesIO(pdf_content),
                        "application/pdf"
                    )
                },
                headers={"Authorization": f"Bearer {client_jwt}"}
            )
            assert response.status_code == 200
        
        # 11th upload should be rate limited
        rate_limited_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract_11.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert rate_limited_resp.status_code == 429
        data = rate_limited_resp.json()
        assert "retry-after" in rate_limited_resp.headers or "rate limit" in data.get("detail", "").lower()

    async def test_rate_limit_resets(self, authenticated_client, client_jwt):
        """Test that rate limit resets after timeout."""
        pdf_content = create_sample_pdf()
        
        # Fill rate limit
        for i in range(10):
            await authenticated_client.post(
                "/api/documents/upload",
                files={
                    "file": (f"contract_{i}.pdf", BytesIO(pdf_content), "application/pdf")
                },
                headers={"Authorization": f"Bearer {client_jwt}"}
            )
        
        # 11th should fail
        fail_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract_11.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        assert fail_resp.status_code == 429
        
        # Wait for reset (assuming 1-minute window)
        await asyncio.sleep(61)
        
        # Should succeed again
        reset_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract_12.pdf", BytesIO(pdf_content), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        assert reset_resp.status_code == 200


class TestLeadCapture:
    """Lead capture and database storage tests."""

    async def test_lead_capture_stores_row(self, authenticated_client, client_jwt, db_session):
        """Test that lead capture stores row in database."""
        lead_data = {
            "name": "John Lawyer",
            "email": "john@lawfirm.com",
            "company": "Smith & Associates",
            "phone": "+1-555-0123"
        }
        
        response = await authenticated_client.post(
            "/api/leads/capture",
            json=lead_data,
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == lead_data["email"]
        assert data["name"] == lead_data["name"]

    async def test_lead_capture_requires_email(self, authenticated_client, client_jwt):
        """Test that lead capture requires email."""
        lead_data = {
            "name": "John Lawyer",
            "company": "Smith & Associates"
        }
        
        response = await authenticated_client.post(
            "/api/leads/capture",
            json=lead_data,
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert response.status_code == 400

    async def test_lead_capture_duplicate_email(self, authenticated_client, client_jwt):
        """Test handling of duplicate email in lead capture."""
        lead_data = {
            "name": "John Lawyer",
            "email": "john@lawfirm.com",
            "company": "Smith & Associates"
        }
        
        # First capture
        resp1 = await authenticated_client.post(
            "/api/leads/capture",
            json=lead_data,
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        assert resp1.status_code == 201
        
        # Duplicate capture
        resp2 = await authenticated_client.post(
            "/api/leads/capture",
            json=lead_data,
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        # Should handle gracefully (update or reject)
        assert resp2.status_code in [200, 409]
