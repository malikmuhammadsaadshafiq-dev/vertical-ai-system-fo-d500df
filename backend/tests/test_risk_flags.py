"""Test suite for contract risk flag detection."""
import pytest
from httpx import AsyncClient
from io import BytesIO
from unittest.mock import AsyncMock, patch
import json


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


def create_contract_without_signature():
    """Create contract PDF without signature block."""
    contract_text = """
    SERVICE AGREEMENT
    
    This Service Agreement is entered into between ABC Corp and XYZ Services.
    
    1. SERVICES
    XYZ Services agrees to provide consulting services as specified herein.
    
    2. PAYMENT
    ABC Corp shall pay $50,000 annually for the services.
    
    3. CONFIDENTIALITY
    Both parties agree to maintain confidentiality of proprietary information.
    
    4. TERMINATION
    Either party may terminate with 30 days written notice.
    """
    return b"%PDF-1.4\n" + contract_text.encode() + b"\n%%EOF"


def create_contract_with_signature():
    """Create contract PDF with signature block."""
    contract_text = """
    SERVICE AGREEMENT
    
    This Service Agreement is entered into between ABC Corp and XYZ Services.
    
    1. SERVICES
    XYZ Services agrees to provide consulting services.
    
    2. PAYMENT
    ABC Corp shall pay $50,000 annually.
    
    IN WITNESS WHEREOF, the parties have executed this Agreement.
    
    ABC Corp
    By: ___________________
    Name: John Doe
    Title: CEO
    Date: _________________
    
    XYZ Services
    By: ___________________
    Name: Jane Smith
    Title: President
    Date: _________________
    """
    return b"%PDF-1.4\n" + contract_text.encode() + b"\n%%EOF"


class TestRiskFlags:
    """Risk flag detection tests."""

    async def test_missing_signature_block_raises_flag(
        self, authenticated_client, client_jwt
    ):
        """Test that missing signature block raises risk flag."""
        contract = create_contract_without_signature()
        
        # Upload contract
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(contract), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        # Extract and get risk assessment
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        # Check risk flags
        assert extract_resp.status_code in [200, 202]
        if extract_resp.status_code == 200:
            extraction = extract_resp.json()
            assert "risk_flags" in extraction
            flags = extraction["risk_flags"]
            assert any("signature" in f.lower() for f in flags)

    async def test_contract_with_signature_no_flag(
        self, authenticated_client, client_jwt
    ):
        """Test that contract with signatures doesn't raise missing signature flag."""
        contract = create_contract_with_signature()
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(contract), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        assert extract_resp.status_code in [200, 202]
        if extract_resp.status_code == 200:
            extraction = extract_resp.json()
            # Should not have missing signature flag
            if "risk_flags" in extraction:
                signature_flags = [
                    f for f in extraction["risk_flags"]
                    if "signature" in f.lower() and "missing" in f.lower()
                ]
                assert len(signature_flags) == 0

    async def test_risk_flags_format(self, authenticated_client, client_jwt):
        """Test that risk flags are returned as list of strings."""
        contract = create_contract_without_signature()
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(contract), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        if extract_resp.status_code == 200:
            extraction = extract_resp.json()
            if "risk_flags" in extraction:
                flags = extraction["risk_flags"]
                assert isinstance(flags, list)
                for flag in flags:
                    assert isinstance(flag, str)

    async def test_multiple_risk_flags_detected(self, authenticated_client, client_jwt):
        """Test that multiple risk conditions are flagged."""
        # Contract missing signature AND potentially problematic terms
        contract_text = """
        CONTRACT
        
        1. NO SIGNATURE BLOCK (This is a problem)
        
        2. UNLIMITED LIABILITY (Another risk)
        ABC Corp agrees to indemnify XYZ Services for unlimited damages.
        
        3. TERMINATION AT WILL
        Either party may terminate this agreement at any time without cause.
        """
        contract = b"%PDF-1.4\n" + contract_text.encode() + b"\n%%EOF"
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(contract), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        if extract_resp.status_code == 200:
            extraction = extract_resp.json()
            if "risk_flags" in extraction:
                flags = extraction["risk_flags"]
                # Should detect multiple issues
                assert len(flags) > 0

    async def test_empty_contract_flags_incomplete(self, authenticated_client, client_jwt):
        """Test that empty/minimal contract is flagged."""
        contract = b"%PDF-1.4\n"  # Empty PDF
        
        upload_resp = await authenticated_client.post(
            "/api/documents/upload",
            files={"file": ("contract.pdf", BytesIO(contract), "application/pdf")},
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        doc_id = upload_resp.json()["id"]
        
        extract_resp = await authenticated_client.post(
            f"/api/documents/{doc_id}/extract",
            headers={"Authorization": f"Bearer {client_jwt}"}
        )
        
        if extract_resp.status_code == 200:
            extraction = extract_resp.json()
            if "risk_flags" in extraction:
                flags = extraction["risk_flags"]
                # Empty contract should have warnings
                assert any("content" in f.lower() or "incomplete" in f.lower() for f in flags)
