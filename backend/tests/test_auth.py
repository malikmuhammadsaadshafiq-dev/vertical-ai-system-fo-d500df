"""Test suite for authentication: magic-link and JWT validation."""
import pytest
from httpx import AsyncClient
from datetime import timedelta
import json
from unittest.mock import AsyncMock, patch
from core.llm_client import complete_text


@pytest.fixture
async def client(app):
    """Test client for FastAPI app."""
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c


@pytest.fixture
async def db_session():
    """Database session for tests."""
    from core.database import SessionLocal
    async with SessionLocal() as session:
        yield session


class TestMagicLink:
    """Magic-link generation and validation tests."""

    async def test_magic_link_generation_success(self, client, db_session):
        """Test successful magic-link generation."""
        email = "lawyer@legal.com"
        response = await client.post(
            "/api/auth/magic-link",
            json={"email": email}
        )
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["email"] == email

    async def test_magic_link_invalid_email(self, client):
        """Test magic-link with invalid email format."""
        response = await client.post(
            "/api/auth/magic-link",
            json={"email": "not-an-email"}
        )
        assert response.status_code == 400
        assert "invalid" in response.json()["detail"].lower()

    async def test_magic_link_missing_email(self, client):
        """Test magic-link request without email."""
        response = await client.post(
            "/api/auth/magic-link",
            json={}
        )
        assert response.status_code == 422

    async def test_magic_link_sends_to_correct_email(self, client, db_session):
        """Test that magic-link is issued for correct email."""
        email1 = "user1@legal.com"
        email2 = "user2@legal.com"
        
        resp1 = await client.post(
            "/api/auth/magic-link",
            json={"email": email1}
        )
        resp2 = await client.post(
            "/api/auth/magic-link",
            json={"email": email2}
        )
        
        token1 = resp1.json()["token"]
        token2 = resp2.json()["token"]
        assert token1 != token2


class TestMagicLinkValidation:
    """Magic-link token validation tests."""

    async def test_magic_link_validation_success(self, client, db_session):
        """Test successful magic-link token validation."""
        email = "lawyer@legal.com"
        
        # Generate magic link
        gen_resp = await client.post(
            "/api/auth/magic-link",
            json={"email": email}
        )
        token = gen_resp.json()["token"]
        
        # Validate token
        validate_resp = await client.post(
            "/api/auth/validate-magic-link",
            json={"token": token}
        )
        assert validate_resp.status_code == 200
        assert "jwt" in validate_resp.json()

    async def test_magic_link_validation_invalid_token(self, client):
        """Test validation with invalid token."""
        response = await client.post(
            "/api/auth/validate-magic-link",
            json={"token": "invalid-token-xyz"}
        )
        assert response.status_code == 401

    async def test_magic_link_expiration(self, client, db_session):
        """Test that expired magic-links are rejected."""
        email = "lawyer@legal.com"
        
        # Generate magic link
        gen_resp = await client.post(
            "/api/auth/magic-link",
            json={"email": email}
        )
        token = gen_resp.json()["token"]
        
        # Mock time to expire the token (simulate 24+ hours passing)
        with patch('core.auth.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value = (
                mock_datetime.utcnow.return_value + timedelta(hours=25)
            )
            
            response = await client.post(
                "/api/auth/validate-magic-link",
                json={"token": token}
            )
            assert response.status_code == 401


class TestJWTValidation:
    """JWT token validation tests."""

    async def test_jwt_in_auth_header(self, client, db_session):
        """Test JWT validation in Authorization header."""
        # First get a JWT
        email = "user@legal.com"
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
        
        # Use JWT to access protected endpoint
        response = await client.get(
            "/api/documents/list",
            headers={"Authorization": f"Bearer {jwt}"}
        )
        assert response.status_code == 200

    async def test_jwt_invalid_signature(self, client):
        """Test JWT with invalid signature is rejected."""
        response = await client.get(
            "/api/documents/list",
            headers={"Authorization": "Bearer invalid.jwt.token"}
        )
        assert response.status_code == 401

    async def test_jwt_missing_bearer_prefix(self, client):
        """Test JWT without Bearer prefix is rejected."""
        response = await client.get(
            "/api/documents/list",
            headers={"Authorization": "invalid-jwt-token"}
        )
        assert response.status_code == 401

    async def test_jwt_missing_auth_header(self, client):
        """Test missing Authorization header on protected endpoint."""
        response = await client.get("/api/documents/list")
        assert response.status_code == 401

    async def test_jwt_expired(self, client, db_session):
        """Test expired JWT is rejected."""
        # Create an expired JWT manually
        from datetime import datetime
        import jwt
        
        payload = {
            "email": "user@legal.com",
            "exp": datetime.utcnow() - timedelta(hours=1)
        }
        secret = "test-secret"
        expired_jwt = jwt.encode(payload, secret, algorithm="HS256")
        
        response = await client.get(
            "/api/documents/list",
            headers={"Authorization": f"Bearer {expired_jwt}"}
        )
        assert response.status_code == 401
